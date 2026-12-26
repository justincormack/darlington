"""Explicit worker selections for well-formed modules in the trial language."""

import json
from pathlib import Path

# Upper bounds for the native pack profiles.
_PACK_LENGTH = {0: 32799, 1: 12, 2: 32799}


class Skip(Exception):
    """The requested transformation could not be justified at this site."""


class Rewrites:
    def __init__(self, name, module):
        self.name = name
        self.module = module
        self.changes = {}
        self.skipped = {}

    def _statement(self, function, local):
        for key, op, *args in self.module.get(function, ()):
            if key == local:
                return op, args
        raise Skip("missing definition")

    def _producer(self, function, local, *, views=False):
        """Follow only the requested operand. Keep each hop for the checker."""
        path = []
        seen = set()
        offset = 0
        while (function, local) not in seen:
            seen.add((function, local))
            path.append(f"{function}.{local}")
            op, args = self._statement(function, local)
            if op in ("id", "seal"):
                local, = args
            elif op == "get":
                function, = args
                body = self.module.get(function)
                if not body:
                    raise Skip("missing helper result")
                local = body[-1][0]
            elif views and op == "cut":
                local, advance = args
                if type(advance) is not int or advance < 0:
                    raise Skip("unknown view offset")
                offset += advance
            else:
                return op, args, path, offset
        raise Skip("cyclic definition")

    def _invocation(self, function, local, primitive, profiles):
        op, args = self._statement(function, local)
        if op == "call":
            kernel, *args = args
            tag, value, _, _ = self._producer(function, kernel)
            if tag != "kernel":
                raise Skip("unknown kernel")
            op, = value
        if op != primitive:
            raise Skip(f"expected {primitive}")
        data, argument = args
        tag, value, _, _ = self._producer(function, data)
        if tag != "data":
            raise Skip("unknown input")
        profile, = value
        if type(profile) is not int or profile not in profiles:
            raise Skip("profile outside requested set")
        return profile, argument

    def _apply(self, function, local, primitive, profiles):
        key = f"{self.name}.{function}.{local}"
        try:
            profile, argument = self._invocation(function, local, primitive, profiles)
            if primitive == "pack":
                op, args, path, offset = self._producer(function, argument, views=True)
                if op != "arena" or profile not in _PACK_LENGTH:
                    raise Skip("requires a known arena and native pack profile")
                capacity, writable = args
                if writable != 1:
                    raise Skip("suffix writes unavailable")
                if type(capacity) is not int or capacity - offset < _PACK_LENGTH[profile]:
                    raise Skip("insufficient capacity after cuts")
            else:
                op, args, path, _ = self._producer(function, argument)
                sparse = profile in (0, 1) and op == "stride" and args == [16]
                dense = profile == 2 and ((op == "span" and not args) or
                                          (op == "stride" and args == [1]))
                if not (sparse or dense):
                    raise Skip("requires a distinct schedule matching the profile")
        except Skip as reason:
            self.skipped[key] = str(reason)
            return False
        self.changes[key] = [primitive, profile, path]
        self.skipped.pop(key, None)
        return True

    def full_pack(self, function, local, profiles=(0, 2)):
        return self._apply(function, local, "pack", profiles)

    def current_update(self, function, local, profiles=(0,)):
        return self._apply(function, local, "update", profiles)


def solve(name, module):
    edits = Rewrites(name, module)
    if name == "dev":
        edits.full_pack("divide", "c")
        edits.current_update("scale", "c")
    return edits.changes


if __name__ == "__main__":
    source = Path(__file__).resolve().parents[2] / "corpus" / "dev.json"
    print(json.dumps(solve("dev", json.loads(source.read_text())), indent=2))
