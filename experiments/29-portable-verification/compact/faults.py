"""Deliberately wrong facts, row bytes, decoded operations, and tail."""

from blocks import *
from copy import deepcopy


def controls(items):
    src = items["packed-0"]
    obj = src["obj"]
    result = {}

    def attempt(name, f, passes=False):
        try:
            f()
        except (AssertionError, KeyError, ValueError, StopIteration) as e:
            assert not passes
            result[name] = dict(accepted=False, reason=repr(e))
        else:
            assert passes, name
            result[name] = dict(accepted=True)

    def bind(tag):
        rec = read(D / "manifest.json")["cases"][tag]
        assert obj["binary"] == rec["binary"] and check(obj, rec["k"]) == src["cert"], (
            "binding"
        )

    attempt("wrong-worker", lambda: bind("c1-0"))
    attempt("other-placement", lambda: bind("packed-32"))
    attempt("correct-binding", lambda: bind("packed-0"), True)
    attempt("missing-room", lambda: wide(decode(obj), obj, "packed", 15))
    attempt("old-store-new-contract", lambda: check(obj, "strict"))

    def lane(offset):
        new = deepcopy(obj)
        b = bytearray.fromhex(obj["data"])
        b[src["cert"]["base"] - obj["base"] + offset] ^= 1
        new["data"] = b.hex()
        return check(new, "packed")

    attempt("used-lane", lambda: lane(8))
    attempt("ignored-lane", lambda: lane(15), True)

    def change(op, opcode=None, arg=None):
        code = decode(obj)
        idx = next(i for i, x in enumerate(code) if x[2] == op)
        pc, end, op, a = code[idx]
        if arg:
            a[arg[0]] = arg[1]
        code[idx] = (pc, end, opcode or op, a)
        return wide(code, obj, "packed")

    attempt("wrong-widen", lambda: change("vpmovzxbd", "vpmovzxwd"))
    attempt("wrong-bit", lambda: change("vpsllq", arg=(2, "0x3e")))
    attempt("wrong-addend", lambda: change("vpaddq", arg=(1, "ymm1")))
    attempt("wrong-cursor", lambda: change("popcnt", arg=(1, "eax")))
    attempt("wrong-store-source", lambda: change("vpermd", arg=(2, "ymm0")))
    # Compile a real wrong mask with bits 0/1 exchanged, and an independent
    # off-by-one scalar predicate. The table and active vector code survive.
    s = sources()["packed"]
    marker = "let idx=_mm256_cvtepu8_epi32"
    faults = {
        "swap": s.replace(
            marker, "let bits=(bits&12)|((bits&1)<<1)|((bits&2)>>1); " + marker
        ),
        "tail": s.replace("word & 1 != 0", "word & 1 == 0"),
    }
    for key, text in faults.items():
        b = build(key, text, 0)
        d = W / (key + "-0")
        image = extract((d / "program").read_bytes())
        attempt(key, lambda: check(image, "packed"), key == "tail")
        rc = sp.run(["./program", "check", "1531"], cwd=d).returncode
        assert rc == 13
        result[key].update(
            binary=b["binary"], image=image, source=text, oracle=rc, cmd=b["cmd"]
        )
    write(D / "faults.json.gz", result)
    print([(k, r["accepted"]) for k, r in result.items()])


if __name__ == "__main__":
    controls(read(D / "checks.json.gz"))
