"""Find native worker applications and emit their producer paths as JSON."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass
class Origin:
    op: str
    args: list
    path: list
    offset: int = 0


def trace(locals_by_function, function, local):
    """Follow one operand to its definition, including helper returns."""
    path = []
    seen = set()
    offset = 0
    is_view = False
    while isinstance(local, str):
        key = (function, local)
        if key in seen:
            break
        seen.add(key)
        row = locals_by_function.get(function, {}).get(local)
        if not row:
            break
        _, op, *args = row
        path.append(f"{function}.{local}")
        if op in ("id", "seal") and len(args) == 1:
            local = args[0]
        elif op == "get" and len(args) == 1:
            function = args[0]
            helper = locals_by_function.get(function)
            if not helper:
                break
            # Statement order is insertion order, and names are fresh.
            local = next(reversed(helper))
        elif op == "cut" and len(args) == 2:
            local, advance = args
            if type(advance) is not int or advance < 0:
                break
            offset += advance
            is_view = True
        else:
            if is_view and op != "arena":
                break
            return Origin(op, args, path, offset)
    return None


def eligible(primitive, profile, arg):
    """Contract checks for the ordinary native profiles."""
    if type(profile) is not int or profile not in (0, 1, 2):
        return False
    if primitive == "pack" and arg.op == "arena" and len(arg.args) == 2:
        words, writable = arg.args
        required = 12 if profile == 1 else 32799
        return (type(words) is int and writable == 1
                and words >= arg.offset + required)
    if primitive == "update":
        if profile in (0, 1):
            return arg.op == "stride" and arg.args == [16]
        return ((arg.op == "span" and not arg.args)
                or (arg.op == "stride" and arg.args == [1]))
    return False


def candidates(name, module):
    """Yield contract-compliant sites independently of the timing policy."""
    index = {fn: {row[0]: row for row in body} for fn, body in module.items()}
    for fn, body in module.items():
        for local, primitive, *operands in body:
            if primitive == "call" and len(operands) == 3:
                kernel = trace(index, fn, operands.pop(0))
                if not kernel or kernel.op != "kernel" or len(kernel.args) != 1:
                    continue
                primitive = kernel.args[0]
            if primitive not in ("pack", "update") or len(operands) != 2:
                continue
            data = trace(index, fn, operands[0])
            if not data or data.op != "data" or len(data.args) != 1:
                continue
            profile = data.args[0]
            arg = trace(index, fn, operands[1])
            if arg and eligible(primitive, profile, arg):
                yield f"{name}.{fn}.{local}", [primitive, profile, arg.path]


# Only use classes supported by training: large packs and unique sparse updates.
SUPPORTED = {("pack", 0), ("pack", 2), ("update", 0)}


def solve(name, module):
    return {site: evidence for site, evidence in candidates(name, module)
            if (evidence[0], evidence[1]) in SUPPORTED}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", type=Path)
    parser.add_argument("--name", help="module name (default: input stem)")
    options = parser.parse_args()
    module = json.loads(options.module.read_text())
    print(json.dumps(solve(options.name or options.module.stem, module), indent=2))
