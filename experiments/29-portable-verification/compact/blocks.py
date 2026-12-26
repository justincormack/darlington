"""Small instruction subset for frozen hot blocks. All assertions are required."""

import re, io, struct
import capstone as cs
from elftools.elf.elffile import ELFFile
from fixed import *

if not __debug__:
    raise RuntimeError("assertions required")


def extract(binary):
    elf = ELFFile(io.BytesIO(binary))
    (symbol,) = elf.get_section_by_name(".symtab").get_symbol_by_name("work")
    pc, n = symbol["st_value"], symbol["st_size"]

    def get(addr, size):
        (off,) = elf.address_offsets(addr, size)
        return binary[off : off + size].hex()

    ro = elf.get_section_by_name(".rodata")
    start = ro["sh_addr"]
    return dict(
        binary=sha(binary),
        entry=pc,
        code=get(pc, n),
        base=start,
        data=get(start, ro["sh_size"]),
    )


def decode(obj):
    raw = bytes.fromhex(obj["code"])
    codes = list(cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64).disasm(raw, obj["entry"]))
    assert sum(x.size for x in codes) == len(raw)
    return [
        (
            x.address,
            x.address + x.size,
            x.mnemonic,
            x.op_str.replace(" ", "").split(","),
        )
        for x in codes
    ]


def const(obj, addr, n):
    off = addr - obj["base"]
    data = bytes.fromhex(obj["data"])
    assert 0 <= off <= len(data) - n
    return data[off : off + n]


def selected(mask):
    return [i for i in range(4) if mask >> i & 1]


def direct(code, k):
    # Entry pointers as named. Index is at the start of four words.
    idx, out, total = ("r8", "rcx", "rdx") if k == "asm" else ("r9", "rdx", "rcx")
    start = next(
        pc
        for pc, _, op, a in code
        if op == "mov" and a[1] == "qwordptr[rdi+" + idx + "*8]"
    )
    ins = {pc: (end, op, a) for pc, end, op, a in code}
    exits = []
    for mask in range(16):
        # Formal sums in Z/(2^64), cursor and sum relative to entry.
        g = {"rax": ("pos", 0), total: ("sum", [-1])}
        writes = {}
        pc = start
        trace = []
        zero = None
        advanced = False
        reads = []
        for _ in range(80):
            end, op, a = ins[pc]
            trace.append(pc)
            x = a[0]
            y = a[-1]
            if op == "add" and x == idx:
                assert y == "4" and not advanced
                advanced = True
                if k != "c1":
                    break
            elif op == "cmp" and a == ["rsi", idx] and advanced:
                break
            elif op == "mov":
                if y.startswith("qwordptr"):
                    m = re.fullmatch(
                        r"qwordptr\[rdi\+" + idx + r"\*8(?:\+(0x[0-9a-f]+|[0-9]+))?\]",
                        y,
                    )
                    assert m and not advanced
                    off = int(m[1] or "0", 0)
                    assert off in (0, 8, 16, 24)
                    reads.append(off // 8)
                    g[x] = ("word", off // 8)
                elif x.startswith("qwordptr"):
                    m = re.fullmatch(r"qwordptr\[" + out + r"\+(r\w+)\*8\]", x)
                    assert m and g[m[1]][0] == "pos" and g[y][0] == "word"
                    dest = g[m[1]][1]
                    assert 0 <= dest < 4
                    writes[dest] = g[y][1]
                elif x.endswith("d") or x.startswith("e"):

                    def whole(r):
                        return "r" + r[1:] if r.startswith("e") else r[:-1]

                    assert y.startswith("e") or y.endswith("d")
                    tag, i = g[whole(y)]
                    assert tag == "word"
                    g[whole(x)] = ("low32", i)
                else:
                    g[x] = g[y]
            elif op == "test":
                assert x.endswith("b") and y == "1"
                tag, i = g[x[:-1]]
                assert tag == "word"
                zero = (mask >> i & 1) == 0
            elif op in ("je", "jne", "jmp"):
                if op != "jmp":
                    assert zero is not None
                if op == "jmp" or zero == (op == "je"):
                    end = int(x, 0)
            elif op == "and" and y == "1":
                r = "r" + x[1:] if x.startswith("e") else x[:-1]
                tag, i = g[r]
                assert tag == "low32"
                g[r] = ("bit", mask >> i & 1)
            elif op == "neg":
                assert g[x][0] == "bit"
                g[x] = ("mask", g[x][1])
            elif op == "and":
                assert g[x][0] == "mask" and g[y][0] == "word"
                g[x] = ("sum", [g[y][1]] if g[x][1] else [])
            elif op == "inc":
                assert g[x][0] == "pos"
                g[x] = ("pos", g[x][1] + 1)
            elif op == "add":
                u, v = g[x], g[y]
                if {u[0], v[0]} == {"bit", "pos"}:
                    g[x] = ("pos", u[1] + v[1])
                else:

                    def terms(z):
                        assert z[0] in ("sum", "word")
                        return z[1] if z[0] == "sum" else [z[1]]

                    g[x] = ("sum", sorted(terms(u) + terms(v)))
            else:
                raise ValueError((pc, op, a))
            if op not in ("je", "jne", "jmp", "test", "mov"):
                zero = None
            pc = end
        else:
            raise ValueError("scalar exit missing")
        want = selected(mask if k != "evenRef" else 15 - mask)
        assert advanced and reads == list(range(4))
        assert g["rax"] == ("pos", len(want)) and g[total] == ("sum", [-1] + want)
        assert [writes[i] for i in range(len(want))] == want
        if k != "c1":
            assert sorted(writes) == list(range(len(want)))
        exits.append(dict(mask=mask, words=want, writes=sorted(writes), pcs=trace))
    return dict(first=start, rows=exits)


def wide(code, obj, k, capacity=16):
    # Values carry group identity. Sums are multisets of contributions.
    assert capacity >= 16, "insufficient room"
    parity = int(k != "even")
    reg = {"rax": ("cursor", [])}
    v = {}
    tables = []
    stores = []
    loads = []
    start = next(
        pc
        for pc, _, op, a in code
        if op == "vmovdqu" and a[-1] == "ymmwordptr[rdi+r8*8]"
    )
    j = next(
        i
        for i, (_, _, op, a) in enumerate(code)
        if op == "jb" and int(a[0], 0) == start
    )
    body = [q for q in code[:j] if q[0] >= start]
    pre = [q for q in code if q[0] < start]
    assert [(op, a) for _, _, op, a in pre[:2]] == [
        ("mov", ["rcx", "rsi"]),
        ("and", ["rcx", "0xfffffffffffffff0"]),
    ]
    assert pre[2][2] == "je"

    def rip(end, mem):
        m = re.fullmatch(r"(?:ymmwordptr|qwordptr)?\[rip\+(0x[0-9a-f]+)\]", mem)
        assert m
        return end + int(m[1], 0)

    for _, end, op, a in pre[3:]:
        x = a[0]
        if op == "lea":
            assert x == "r9"
            base = rip(end, a[1])
        elif op == "vpxor" and x == a[1] == a[2]:
            v["y" + x[1:]] = ("zero",)
        elif op == "vpbroadcastq":
            assert const(obj, rip(end, a[1]), 8) == struct.pack("<Q", 1)
            v[x] = ("one",)
        elif op == "vmovdqa":
            addr = rip(end, a[1])
            assert addr % 32 == 0 and const(obj, addr, 32) == struct.pack(
                "<4Q", 0, 1, 2, 3
            )
            v[x] = ("lanes",)
        else:
            assert op == "nop" or (op == "xor" and a[0] == a[1] in ("eax", "r8d"))
    assert body[-2][2:] == ("add", ["r8", "0x10"]) and body[-1][2:] == (
        "cmp",
        ["r8", "rcx"],
    )
    acc = "y" + code[j + 1][3][1][1:]
    assert v[acc] == ("zero",)
    v[acc] = ("sum", [-1])
    before = v.copy()

    def full(x):
        if x == "eax":
            return "rax"
        assert re.fullmatch("r1[01]d", x), x
        return x[:-1]

    for pc, end, op, a in body[:-2]:
        x, y = a[:2]
        z = a[-1]
        # Only the typed destinations used here are supported. Writing
        # the low half of a vector invalidates any previous full value.
        if x.startswith("xmm"):
            assert op == "vmovq"
            v.pop("y" + x[1:], None)
        if x.startswith("ymm") and not x.startswith("ymmwordptr"):
            assert y != "x" + x[1:] or op == "vpbroadcastq"
        if op == "vmovdqu" and "[rdi+" in y:
            m = re.fullmatch(r"ymmwordptr\[rdi\+r8\*8(?:\+(0x[0-9a-f]+))?\]", y)
            assert m and int(m[1] or "0", 0) == 32 * len(loads)
            v[x] = ("words", len(loads))
            loads.append(pc)
        elif op == "vpsllq":
            assert z == "0x3f" and v[y][0] == "words"
            v[x] = ("sign", v[y][1])
        elif op == "vmovmskpd":
            assert v[y][0] == "sign"
            reg[full(x)] = ("bits", v[y][1], 1)
        elif op == "xor":
            if x == y:
                reg[full(x)] = ("zero",)
            else:
                assert y == "0xf" and reg[full(x)][0] == "bits"
                t, i, b = reg[full(x)]
                reg[full(x)] = (t, i, 1 - b)
        elif op == "popcnt":
            t, i, b = reg[full(y)]
            assert t == "bits" and b == parity
            reg[full(x)] = ("count", i)
        elif op == "shl":
            t, i, b = reg[full(x)]
            assert y == "5" and t == "bits"
            reg[full(x)] = ("bytes", i, b)
        elif op in ("vpmovzxbd", "vmovdqu") and y.endswith("]"):
            if op == "vpmovzxbd":
                m = re.fullmatch(r"qwordptr\[r9\+(r\w+)\*8\]", y)
                width = 1
            else:
                m = re.fullmatch(r"ymmwordptr\[(r\w+)\+r9\]", y)
                width = 4
            assert m, (pc, y)
            t, i, b = reg[m[1]]
            assert b == parity and t == ("bits" if width == 1 else "bytes")
            v[x] = ("indices", i, width)
            tables.append([pc, i, width])
        elif op == "vpermd":
            t, i, width = v[y]
            assert t == "indices" and v[z] == ("words", i)
            v[x] = ("permuted", i, width)
        elif op in ("vmovdqu", "vpmaskmovq"):
            m = re.fullmatch(r"ymmwordptr\[rdx\+(r\w+)\*8\]", x)
            assert m and reg[m[1]] == ("cursor", list(range(len(stores))))
            t, i, width = v[z]
            assert t == "permuted" and i == len(stores)
            masked = op == "vpmaskmovq"
            if masked:
                assert v[y] == ("prefix", i)
            if k == "strict":
                assert masked
            stores.append(dict(pc=pc, i=i, width=width, masked=masked))
        elif op == "vmovq":
            assert reg[y][0] == "count"
            v[x] = reg[y]
        elif op == "vpbroadcastq":
            assert v[y][0] == "count"
            v[x] = ("broadcast", v[y][1])
            v.pop("x" + x[1:], None)
        elif op == "vpcmpgtq":
            if v[y] == ("zero",):
                assert v[z][0] == "sign"
                v[x] = ("accept", v[z][1], 1)
            else:
                assert v[y][0] == "broadcast" and v[z] == ("lanes",)
                v[x] = ("prefix", v[y][1])
        elif op == "vpcmpeqq":
            assert v[z] == ("zero",) and v[y][0] == "low"
            v[x] = ("accept", v[y][1], 0)
        elif op == "vpand":
            u, w = v[y], v[z]
            if u[0] != "words":
                u, w = w, u
            assert u[0] == "words"
            if w == ("one",):
                v[x] = ("low", u[1])
            else:
                assert w == ("accept", u[1], parity)
                v[x] = ("sum", [u[1]])
        elif op == "vpaddq":
            u, w = v[y], v[z]
            assert u[0] == w[0] == "sum"
            v[x] = ("sum", sorted(u[1] + w[1]))
        elif op == "add":
            u, w = reg[x], reg[y]
            if w[0] != "count":
                u, w = w, u
            assert u[0] == "cursor" and w[0] == "count"
            reg[x] = ("cursor", u[1] + [w[1]])
        elif op == "mov" and x == "rax":
            reg[x] = reg[y]
        else:
            raise ValueError((pc, op, a))
    assert len(loads) == len(stores) == len(tables) == 4
    assert reg["rax"] == ("cursor", [0, 1, 2, 3]) and v[acc] == (
        "sum",
        [-1, 0, 1, 2, 3],
    )
    for r, w in before.items():
        if r != acc:
            assert v[r] == w
    (width,) = {s["width"] for s in stores}
    assert width == (4 if k == "dword" else 1)
    rows = []
    for mask in range(16):
        row = const(obj, base + 8 * width * mask, 8 * width)
        decoded = [row[i * width] & 7 for i in range(8)]
        want = [j for i in selected(mask) for j in (2 * i, 2 * i + 1)]
        assert decoded[: len(want)] == want, ("used lane", mask)
        rows.append(dict(mask=mask, decoded=decoded))
    return dict(
        first=start,
        last=body[-1][0],
        acc=acc,
        stores=stores,
        loads=loads,
        tables=tables,
        base=base,
        rows=rows,
    )


def check(obj, k):
    code = decode(obj)
    if k in ("c0", "c1", "evenRef", "asm"):
        return direct(code, k)
    return wide(code, obj, k)
