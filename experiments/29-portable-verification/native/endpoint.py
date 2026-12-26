"""Match linked scalar endpoint templates. Live-ins are explicit in report.md."""

import itertools
from evaluate import *
from stack import extract, need, Unknown, target, ORDINARY
from elftools.elf.elffile import ELFFile

LOCAL = ROOT / "endpoint.json.gz"


def equations():
    # BZHI sets output bit j iff j is below unsigned low byte of the index
    # and bit j was set. Test every possible remainder and position.
    for r, j in itertools.product(range(64), repeat=2):
        bit = 1 << j
        assert (bit if j < (r & 255) else 0) == bit & ((1 << r) - 1)
    # This establishes the address condition for every permitted p.
    # n >= ceil(p/64), i+1 <= n+1, and i < n for an actual x read.
    for p in range(8192 * 64 + 1):
        i, r = p >> 6, p & 63
        least = (p + 63) // 64
        assert i * 64 + r == p and i <= least and (not r or i < least)
    return dict(mask_bits=4096, positions=p + 1)


def match(path, name):
    base, code, _ = extract(path)
    log = []

    def check(offset, *pattern):
        pc = base + offset
        for expected in pattern:
            need(pc in code, "missing instruction")
            i = code[pc]
            raw = i.mnemonic + " " + i.op_str
            need(raw == expected, f"{pc - base:#x}: {raw} != {expected}")
            log.append([pc - base, i.bytes.hex(), raw])
            pc += i.size
        return pc - base

    def edge(op, offset):
        return f"{op} {base + offset:#x}"

    def correction(p, idx, count, skip):
        # Remainder zero takes the JE before BZHI's memory operand.
        return (
            f"and {p}, 0x3f",
            edge("je", skip),
            f"bzhi {count}, qword ptr [rdi + {idx}*8], {p}",
            f"popcnt {count}, {count}",
        )

    def query(j, dst, hi):
        return f"mov {dst}, dword ptr [rdx + {j}*8{' + 4' if hi else ''}]"

    if name.startswith("p9"):
        start, lo, combine = (
            (0x617, 0x63A, 0x600) if name == "p9-ordinary" else (0x21B, 0x23E, 0x200)
        )
        end = check(
            start,
            query("rax", "ebx", True),
            "mov esi, ebx",
            "shr esi, 6",
            "xor r10d, r10d",
            "mov r11d, 0",
            *correction("rbx", "rsi", "r11", lo),
        )
        need(end == lo, "upper branch")
        check(
            lo,
            query("rax", "r14d", False),
            "mov ebx, r14d",
            "shr ebx, 6",
            *correction("r14", "rbx", "r10", combine),
            edge("jmp", combine),
        )
        check(
            combine,
            "add r11d, dword ptr [r9 + rsi*4]",
            "add r10d, dword ptr [r9 + rbx*4]",
            "sub r11d, r10d",
            "mov dword ptr [r8 + rax*4], r11d",
        )
    else:
        if name == "b0-ordinary":
            start, lo, hi, store = 0x60, 0x264, 0x278, 0x50
            j, a, b, c, d, total = "rsi", "r11", "r9", "rbx", "r10", "ebp"
            low, high = "r11d", "r9d"
            quotients = ("mov ebx, r11d", "shr ebx, 6", "mov r10d, r9d", "shr r10d, 6")
            preserve = {"rsi", "r11", "r9", "rbx", "r10", "rdi", "r8"}
        else:
            start, lo, hi, store = 0x20, 0x64, 0x78, 0x10
            j, a, b, c, d, total = "rax", "rbx", "r10", "r14", "r11", "r9d"
            low, high = "ebx", "r10d"
            quotients = (
                "mov r14d, ebx",
                "shr r14d, 6",
                "mov r11d, r10d",
                "shr r11d, 6",
            )
            preserve = {"rax", "rbx", "r10", "r14", "r11", "rdi", "r8"}
        end = check(start, query(j, low, False), query(j, high, True), *quotients)
        # Follow both successors across the opaque whole-word reduction.
        # Verify preservation of query registers. Assume the resulting total.
        pending = [base + end]
        seen = set()
        while pending:
            pc = pending.pop()
            if pc in seen or pc == base + lo:
                continue
            need(base + end <= pc < base + lo and pc in code, "unmodelled edge")
            seen.add(pc)
            i = code[pc]
            if i.mnemonic.startswith("j"):
                pending.append(target(i, {}))
            else:
                need(i.mnemonic in ORDINARY, "unmodelled operation")
            if i.mnemonic != "jmp":
                pending.append(pc + i.size)
            for reg in i.regs_access()[1]:
                r = i.reg_name(reg)
                aliases = {
                    "rax": {"eax", "ax", "al", "ah"},
                    "rbx": {"ebx", "bx", "bl", "bh"},
                    "rsi": {"esi", "si", "sil"},
                    "rdi": {"edi", "di", "dil"},
                }
                need(
                    all(
                        r != q and r not in aliases.get(q, {q + "d", q + "w", q + "b"})
                        for q in preserve
                    ),
                    "clobbered live-in",
                )
        end = check(lo, *correction(a, c, a, hi), f"sub {total}, {low}")
        need(end == hi, "lower branch")
        check(
            hi, *correction(b, d, b, store), f"add {total}, {high}", edge("jmp", store)
        )
        check(store, f"mov dword ptr [r8 + {j}*4], {total}")
    return dict(
        entry=base,
        start=start,
        steps=log,
        binary=digest(path),
        checker=digest(Path(__file__)),
        decoder=digest(ROOT / "stack.py"),
    )


def mutants():
    d = W / "faults"
    d.mkdir(exist_ok=True)
    src = W / "b0-ordinary/program0"
    base, code, _ = extract(src)
    out = {}
    # Change high endpoint remainder mask or reverse its zero guard.
    for label, offset, old, new in [
        ("mask", 0x278, 63, 31),
        ("branch", 0x27C, 0x84, 0x85),
    ]:
        i = code[base + offset]
        with src.open("rb") as f:
            pos = next(ELFFile(f).address_offsets(i.address))
        at = pos + (i.size - 1 if label == "mask" else 1)
        data = bytearray(src.read_bytes())
        assert data[at] == old
        data[at] = new
        path = d / label
        path.write_bytes(data)
        path.chmod(0o755)
        try:
            match(path, "b0-ordinary")
        except Unknown as exc:
            err = str(exc)
        else:
            raise ValueError("accepted mutant")
        calls = []
        run(d, calls, ["./" + label, "check", "401"], crash=True)
        assert calls[0]["status"] != 0
        out[label] = dict(
            hash=digest(path),
            at=at,
            diagnostic=err,
            oracle=calls[0],
            stack=assess(path, certificate(path), 4096),
        )
    # E28 equivalent source edit (lo >> 6).
    edit = prepare(d, "be", "ordinary", "ordinary")
    out["edit"] = dict(
        build=edit,
        local=measured(match, d / "program0", "b0-ordinary"),
        tests=validate(d, edit),
    )
    return out


if __name__ == "__main__":
    out = {}
    for name, r in read(DATA)["builds"].items():
        if r["key"] not in ("b0", "p9"):
            continue
        out[name] = []
        for q in r["programs"]:
            v = measured(match, W / name / q["file"], name)
            assert v["result"]["binary"] == q["binary"]
            print(name, q["file"], len(v["result"]["steps"]))
            out[name].append(v)
    archive(LOCAL, dict(checks=out, lemma=measured(equations), controls=mutants()))
