"""Independent evaluator cross-check, restricted to the frozen local premises.

Interprets GNU objdump operand text, without Capstone or author code. Unsupported
operations and missing live-ins abort. For reasoning details see review.md.
"""

import csv
import gzip
import traceback
import json
import re
import subprocess as sp
import sys
import time

from elftools.elf.elffile import ELFFile

from hints import ROOT, W, sha

if not __debug__:
    raise RuntimeError("Assertions are required")

# Independent of the number of permutes in a candidate under review.
WIDTH = {
    name: k
    for k, ids in {
        4: "HD1 HD3 a39d89 4fe907",
        8: "MD1 MD2 MD3 f261bc b14b0b",
        12: "9874dd",
        16: "packed dword 5579a2 9b9a40 fc4c52 AD1 AD2 AD3 9b05d2 HD2 6ebb06 f9c282 08ebdd 09f6b5 06d72e a52017 f7bb13",
        24: "d47fed e5a6a2",
        32: "cc9a50 0c4b48 47351a 920188 0aa52f",
    }.items()
    for name in ids.split()
}


def region(path, h):
    # Verify contiguous instructions and fall-through, recorded mappings and
    # readable ELF load segments. Each decoding must match the loaded bytes.
    with path.open("rb") as f:
        elf = ELFFile(f)

        def read(address, n, execute=False):
            (seg,) = [
                s
                for s in elf.iter_segments()
                if s["p_type"] == "PT_LOAD"
                and s["p_vaddr"] <= address
                and address + n <= s["p_vaddr"] + s["p_filesz"]
            ]
            assert seg["p_flags"] == (5 if execute else 4)
            off = address - seg["p_vaddr"]
            return seg.data()[off : off + n]

        asm = sp.check_output(
            ["objdump", "-d", "-Mintel", "--insn-width=16", "--disassemble=work", path],
            text=True,
        )
        start, back = h["header"], h["back"]
        (tabreg,) = [r for r, v in h["roles"].items() if v == "table"]
        lines = {}
        for l in asm.splitlines():
            m = re.fullmatch(r"\s*([0-9a-f]+):\t([^\t]+)\t(.*)", l)
            if m:
                pc = int(m[1], 16)
                lines[pc] = (bytes.fromhex(m[2]), " ".join(m[3].split()))
        cursor = start
        code = []
        refs = []
        for pc, (raw, op) in lines.items():
            if pc > back:
                break
            if pc < start:
                a = re.match(r"lea " + tabreg + r",\[rip\+(0x[0-9a-f]+)\]", op)
                if a:
                    assert read(pc, len(raw), True) == raw
                    refs.append(pc + len(raw) + int(a[1], 16))
                continue
            assert pc == cursor and raw == read(pc, len(raw), True)
            code.append((pc, op))
            cursor += len(raw)
        assert refs == [h["table"]] and code[-1][0] == back and cursor in lines
        widths = {
            1 if o.startswith("vpmovzxbd ") else 4
            for _, o in code
            if o.startswith(("vpmovzxbd ", "vmovdqa ", "vmovdqu "))
            and " PTR [" in o
            and tabreg in re.findall(r"\b(?:r\w+)\b", o.split("[")[1])
        }
        (w,) = widths
        payload = read(h["table"], 128 * w)
        # Ordered low 3 bits for *both* dword halves of every committed lane.
        for m in range(16):
            expected = [i for i in range(8) if m & (1 << (i // 2))]
            row = payload[m * 8 * w : (m + 1) * 8 * w]
            assert [row[w * i] & 7 for i in range(len(expected))] == expected
        return code, cursor, w, payload


class Poly(dict):
    """Affine terms. The symbol '1' denotes the constant term."""

    def __add__(a, b):
        if isinstance(b, int):
            b = const(b)
        z = {n: a.get(n, 0) + b.get(n, 0) for n in a.keys() | b.keys()}
        return Poly({n: c for n, c in z.items() if c})

    __radd__ = __add__

    def __mul__(a, k):
        return Poly({n: c * k for n, c in a.items() if c * k})

    __rmul__ = __mul__

    def __sub__(a, b):
        return a + (-1 * b)

    def atom(a, prefix):
        (name,) = list(a)
        assert name.startswith(prefix) and a[name] == 1
        return int(name[1:])

    def small(a):
        # Narrow reads/writes only used on cursor terms, counts and masks.
        lim = 0
        for t, m in a.items():
            assert m >= 0
            lim += m * {"c": 131072, "1": 1, "w": 4, "m": 15}[t[0]]
        assert lim < 2**32
        return a


def const(x):
    return Poly({"1": x} if x else {})


def sym(t):
    return Poly({t: 1})


P, Q, A, B, T, C = map(sym, ["p", "q", "A", "B", "table", "c"])


def mask(j):
    return sym(f"m{j}")


def count(j):
    return sym(f"w{j}")


def regname(x):
    if re.fullmatch("r([abcd]x|[sd]i|8|9|10|11|14)", x):
        return x
    if re.fullmatch("e[abcd]x", x):
        return "r" + x[1:]
    if re.fullmatch("r(8|9|10|11|14)d", x):
        return x[:-1]
    raise ValueError(x)


def state(h, k, r, post=False):
    # q complete groups of k plus residue r, p processed groups.
    p = P + int(post)
    n = k * Q + r
    i = k * p
    c = C + sum(count(j) for j in range(k // 4)) if post else C
    role = {
        "input": A,
        "output": B,
        "c": c,
        "table": T,
        "n": n,
        "i": i,
        "input+i": A + 8 * i,
        "input+i+4": A + 8 * i + 32,
        "input+i+28": A + 8 * i + 224,
        "n-i": n - i,
        "n-i-12": n - i - 12,
        "n-4": n - 4,
    }
    if k % 4 == 0:
        role.update(
            {"floor(n/4)*4": n - r % 4, "i/4": p * (k // 4), "n%4": const(r % 4)}
        )
    if k % 8 == 0:
        role.update(
            {
                "floor(n/8)*2": Q * (k // 4) + 2 * (r // 8),
                "floor((n-i)/8)*2": (Q - p) * (k // 4) + 2 * (r // 8),
            }
        )
    if k % 16 == 0:
        role.update({"floor(n/16)*16": n - r % 16, "n%16": const(r % 16)})
    role[f"floor((n-i)/{k})"] = Q - p
    gs = {}
    vs = {}
    for reg, v in h["roles"].items():
        if v == "sum":
            vs[reg] = ("s", sym(reg))
        elif v == "zero":
            vs[reg] = ("zero",)
        else:
            gs[reg] = role[v]
    return gs, vs


def bounds(a, k, r, taken):
    # Exact extrema of an affine expression on the triangle (continuation)
    # or line segment (exit) of possible processed and total block counts.
    hi = (131072 - r) // k
    vertices = [(0, 2), (0, hi), (hi - 2, hi)] if taken else [(0, 1), (hi - 1, hi)]
    vals = [
        sum(m * {"p": p, "q": q, "1": 1}[n] for n, m in a.items()) for p, q in vertices
    ]
    return min(vals), max(vals)


def branch(jump, flags, k, r):
    kind, lhs, rhs = flags
    for take in [False, True]:
        for term in [lhs, rhs]:
            lo, hi = bounds(term, k, r, take)
            if kind == "unsigned":
                assert 0 <= lo <= hi < 2**64
        lo, hi = bounds(lhs - rhs, k, r, take)
        if jump == "jne":
            assert -(2**64) < lo <= hi < 2**64
            assert (hi < 0 or lo > 0) if take else lo == hi == 0
        else:
            assert kind == "unsigned"
            if jump == "jb":
                assert hi < 0 if take else lo >= 0
            elif jump == "jae":
                assert lo >= 0 if take else hi < 0
            elif jump == "jbe":
                assert hi <= 0 if take else lo > 0
            else:
                raise ValueError(jump)


def iteration(code, h, w, k, r, allowed):
    gs, vs = state(h, k, r)
    flags = None
    loaded = []
    rows = []
    stores = []
    cursor = C

    def get(x):
        if x.startswith("0x"):
            t = int(x, 16)
            return const(t if t < 2**63 else t - 2**64)
        val = gs[regname(x)]
        return val if regname(x) == x else val.small()

    def put(x, val):
        if regname(x) in ("rbx", "r14"):
            assert regname(x) in allowed
        gs[regname(x)] = val if regname(x) == x else val.small()

    def address(x):
        assert x.startswith("[") and x.endswith("]")
        bits = x[1:-1].replace("-", "+-").split("+")
        val = const(0)
        for term in bits:
            if term.startswith(("0x", "-0x")):
                val += int(term, 16)
            else:
                reg, _, scale = term.partition("*")
                assert reg == regname(reg)
                val += get(reg) * int(scale or "1")
        return val

    def load(group_addr):
        (j,) = [j for j in range(k // 4) if group_addr == A + 8 * k * P + 32 * j]
        loaded.append(j)
        return ("words", j)

    def lookup(row_addr, size):
        assert size == w
        (j,) = [j for j in range(k // 4) if row_addr == T + 8 * w * mask(j)]
        rows.append(j)
        return ("indices", j)

    for pc, text in code:
        op, args = text.split(" ", 1)
        a = args.split(",")
        x = a[0]
        y = a[1] if len(a) > 1 else None
        z = a[2] if len(a) > 2 else None
        if op.startswith("j"):
            assert pc == h["back"] and int(x.split()[0], 16) == h["header"]
            branch(op, flags, k, r)
            continue
        assert pc < h["back"]
        if op.startswith("v"):
            # Only VEX YMM versions in the observed bodies. Reject any other
            # register width or memory size, even for a known opcode.
            for operand in a:
                if "PTR" in operand:
                    assert operand.startswith(
                        "QWORD PTR [" if op == "vpmovzxbd" else "YMMWORD PTR ["
                    )
                if operand.startswith(("xmm", "ymm", "zmm")):
                    assert re.fullmatch(r"ymm(?:[0-9]|1[0-5])", operand)
            if op == "vmovdqu" and x.startswith("YMMWORD PTR "):
                assert address(x.removeprefix("YMMWORD PTR ")) == B + 8 * cursor
                j = len(stores)
                assert vs[y] == ("packed", j)
                stores.append(j)
                cursor += count(j)
            elif op in ("vmovdqu", "vmovdqa"):
                addr = address(y.removeprefix("YMMWORD PTR "))
                if op == "vmovdqa":
                    assert h["table"] % 32 == 0 and "table" in addr
                vs[x] = lookup(addr, 4) if "table" in addr else load(addr)
            elif op == "vpmovzxbd":
                vs[x] = lookup(address(y.removeprefix("QWORD PTR ")), 1)
            elif op == "vpxor":
                assert y == z
                vs[x] = ("zero",)
            elif op == "vpsllq":
                t, j = vs[y]
                assert t == "words" and z == "0x3f"
                vs[x] = ("sign", j)
            elif op == "vmovmskpd":
                t, j = vs[y]
                assert t == "sign"
                put(x, mask(j))
            elif op == "vpcmpgtq":
                t, j = vs[z]
                assert t == "sign" and vs[y] == ("zero",)
                vs[x] = ("keep", j)
            elif op == "vpand":
                u, v = vs[y], vs[z]
                if u[0] != "words":
                    u, v = v, u
                assert u[0] == "words" and v == ("keep", u[1])
                vs[x] = ("s", sym(f"g{u[1]}"))
            elif op == "vblendvpd":
                t, j = vs[z]
                assert t == "words" and vs[y] == ("zero",) and vs[a[3]] == ("sign", j)
                vs[x] = ("s", sym(f"g{j}"))
            elif op == "vpaddq":
                assert vs[y][0] == vs[z][0] == "s"
                vs[x] = ("s", vs[y][1] + vs[z][1])
            elif op == "vpermd":
                t, j = vs[z]
                assert t == "words" and vs[y] == ("indices", j)
                vs[x] = ("packed", j)
            else:
                raise ValueError((op, args))
        elif op == "mov":
            put(x, get(y))
        elif op == "lea":
            put(x, address(y))
        elif op == "xor":
            assert x == y
            put(x, const(0))
            flags = None
        elif op == "popcnt":
            put(x, count(get(y).atom("m")))
            flags = None
        elif op == "shl":
            assert y == "0x5"
            put(x, 32 * get(x))
            flags = None
        elif op in ("cmp", "sub"):
            assert regname(x) == x
            lhs, rhs = get(x), get(y)
            flags = ("unsigned", lhs, rhs)
            if op == "sub":
                put(x, lhs - rhs)
        elif op in ("add", "dec"):
            val = get(x) + (get(y) if y else -1)
            put(x, val)
            flags = ("zero", val, const(0))
        else:
            raise ValueError((op, args))
    assert code[-1][1].startswith("j")
    assert sorted(loaded) == sorted(rows) == stores == list(range(k // 4))
    endg, endv = state(h, k, r, True)
    if h["roles"].get("rcx") == "i" and h["roles"].get("rax") == "table":
        endg["r10"] = k * P + k
    assert all(gs[x] == a for x, a in endg.items()), (gs, endg)
    before = sum(sym(f"g{j}") for j in stores)
    after = const(0)
    for x, a in endv.items():
        if a[0] == "zero":
            assert vs[x] == a
        else:
            assert vs[x][0] == "s"
            before += a[1]
            after += vs[x][1]
    assert before == after
    return dict(loads=loaded, lookups=rows, stores=stores, sums=after, flags=flags)


def audit(path, h, k):
    # In these files, only the MD prologues and f261bc save callee-saved
    # registers. This is a precondition, established outside the region.
    allowed = (
        {"rbx", "r14"}
        if "n-4" in h["roles"].values()
        else ({"rbx"} if "i/4" in h["roles"].values() else set())
    )
    code, exitpc, w, payload = region(path, h)
    for r in range(k):
        step = iteration(code, h, w, k, r, allowed)
    return dict(
        k=k,
        exit=exitpc,
        width=w,
        table_sha256=sha(payload),
        count=len(code),
        instructions=code,
        example_last_residue=step,
    )


def main(record):
    start = time.monotonic()
    bindings = json.loads((ROOT / "roles.json").read_text())
    results = {}
    timing = []
    for name, h in bindings.items():
        path = W / "links" / name
        assert sha(path.read_bytes()) == h["binary"]
        t = time.monotonic()
        x = audit(path, h, WIDTH[path.stem])
        timing.append((name, time.monotonic() - t))
        results[name] = dict(**x, binary=h["binary"])
    elapsed = time.monotonic() - start
    assert len(results) == 68
    controls = {}
    with (ROOT.parent / "faults/manifest.csv").open() as f:
        for row in csv.DictReader(f):
            name, parent = row["name"], row["parent"]
            path = W / "faults" / (name + ".0")
            assert sha(path.read_bytes()) == row["mutant"]
            h = bindings[parent + ".0"]
            assert h["binary"] == row["original"]
            t = time.monotonic()
            try:
                result = dict(status="covered", record=audit(path, h, WIDTH[parent]))
            except (ValueError, AssertionError, KeyError, TypeError, IndexError) as e:
                reason = traceback.extract_tb(e.__traceback__)[-1]
                result = dict(status="unknown", stop=reason.name, rule=reason.line)
            timing.append((name, time.monotonic() - t))
            controls[name] = dict(**row, **result)
    print(
        "originals",
        len(results),
        "elapsed",
        round(elapsed, 3),
        "total",
        round(time.monotonic() - start, 3),
    )
    print("instruction occurrences", sum(x["count"] for x in results.values()))
    for kind in ["valid", "bad", "outside"]:
        links = [r for r in controls.values() if r["classification"] == kind]
        print(
            kind,
            len(links),
            "covered",
            [r["name"] for r in links if r["status"] == "covered"],
        )
    data = dict(
        records=results,
        controls=controls,
        verifier=sha((ROOT / "review.py").read_bytes()),
        roles=sha((ROOT / "roles.json").read_bytes()),
    )
    payload = json.dumps(data, sort_keys=True).encode()
    out = ROOT / "review.json.gz"
    if record:
        out.write_bytes(gzip.compress(payload, mtime=0))
        with (ROOT / "review.csv").open("w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("case", "elapsed_s"))
            w.writerows(timing)
    assert gzip.decompress(out.read_bytes()) == payload


if __name__ == "__main__":
    main("--record" in sys.argv)
