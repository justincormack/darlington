#!/usr/bin/env python3
"""Compare instruction boundaries in named functions with GNU objdump."""
import hashlib
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from elftools.elf.elffile import ELFFile

here = Path(__file__).resolve().parent
cache = Path(os.getenv("KRAKEN35", "/tmp/kraken35")).resolve()
toolchain = "leanprover/lean4:v4.37.1"


def check(ok, why):
    if not ok:
        raise SystemExit(why)


def functions(elf, names):
    check(elf.header.e_machine == "EM_X86_64" and elf.little_endian and
          elf.elfclass == 64 and elf.header.e_type == "ET_EXEC", "expected non-PIE x86-64")
    table = elf.get_section_by_name(".symtab")
    seen = set()
    for name in names:
        syms = table.get_symbol_by_name(name) or []
        check(len(syms) == 1, f"missing or ambiguous symbol {name}")
        sym = syms[0]
        pc, n = sym["st_value"], sym["st_size"]
        check(sym["st_info"].type == "STT_FUNC" and n > 0, f"unsized/non-function {name}")
        loads = [s for s in elf.iter_segments()
                 if s["p_type"] == "PT_LOAD" and s["p_flags"] & 1 and
                 s["p_vaddr"] <= pc and pc+n <= s["p_vaddr"]+s["p_filesz"]]
        check(len(loads) == 1, f"expected one file-backed executable mapping for {name}")
        offset = pc - loads[0]["p_vaddr"]
        check(seen.isdisjoint(range(pc, pc+n)), "overlapping functions")
        seen.update(range(pc, pc+n))
        yield name, pc, loads[0].data()[offset:offset+n]


def main(exe, names):
    image = Path(exe).read_bytes()
    print(Path(exe).name, hashlib.sha256(image).hexdigest())
    funcs = list(functions(ELFFile(io.BytesIO(image)), names))
    program = (here / "Decode35.lean").read_text()
    for _, pc, data in funcs:
        program += f"\n#eval walk35 {pc} {list(data)}\n"
    env = dict(os.environ, LEAN_PATH=f"{cache}/kraken/f354d1e3/.lake/build/lib/lean:{cache}")
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        src = Path(tmp) / "Check.lean"
        src.write_text(program)
        result = subprocess.run(["lean", "+"+toolchain, src], env=env, capture_output=True, text=True)
        check(result.returncode == 0, result.stdout + result.stderr)
        copy = Path(tmp) / "sample"
        copy.write_bytes(image)
        dis = subprocess.check_output(["objdump", "-dw", copy], text=True)
    gnu = {int(m[1],16): (bytes.fromhex(m[2]),m[3]) for m in
           re.finditer(r"^\s*([a-f0-9]+):\t([0-9a-f ]+)\t(.+)$", dis, re.M)}
    rows = iter(s for s in result.stdout.splitlines() if s.startswith("row "))
    starts, edges = set(), set()
    proofs = [(here / 'Decode35.lean').read_text()]
    for name, pc, data in funcs:
        print(f"{name} [{pc:#x},{pc+len(data):#x}) {len(data)} bytes")
        i = 0
        while i < len(data):
            row = next(rows, None)
            check(row, "missing decoder output")
            _, a, size, tag, rel, term = row.split(" ", 5)
            a, size = int(a), int(size)
            raw = data[i:i+size]
            check(a == pc+i and len(raw) == size and size > 0, "noncontiguous decode")
            check(a in gnu and gnu[a][0] == raw, f"objdump boundary mismatch {a:#x}")
            starts.add(a)
            proofs.append(f'example : boundary35 {list(raw)} = some ({size}, "{tag}", {int(rel)}) := rfl')
            if tag not in ("ret", "jmp"):
                edges.add(a+size)
            target = ""
            if tag in ("call", "jmp", "jcc"):
                dest = a+size+int(rel)
                edges.add(dest)
                target = f" -> {dest:#x}"
                check(int(gnu[a][1].split()[1],16) == dest, "GNU target mismatch")
            print(f"  {a:#x} {raw.hex()} {gnu[a][1]} | {tag}{target} {term.replace('Kraken.X64.', '')}")
            i += size
    check(next(rows, None) is None, "excess output")
    check(edges <= starts, f"control flow outside instruction starts {edges-starts}")
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        proof = Path(tmp) / "Boundaries.lean"
        proof.write_text("\n".join(proofs))
        subprocess.run(["lean", "+"+toolchain, proof], env=env, check=True)
    print(f"covered {len(starts)} instructions, {sum(len(d) for _,_,d in funcs)} bytes")


if __name__ == "__main__":
    check(len(sys.argv) >= 3, "usage: decode.py ELF SYMBOL...")
    main(sys.argv[1], sys.argv[2:])
