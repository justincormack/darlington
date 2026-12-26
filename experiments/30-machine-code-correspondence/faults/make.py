"""Generate paired Experiment 30 controls from the linked compaction kernels.

Edit a few instruction spans at fixed offsets inside work or one table byte.
Do not change any original executable. The evaluator keeps the unchanged loop
addresses and live register assumptions. Use on the pinned x86-64-v3 host.
"""

import csv
import hashlib
import io
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

import capstone as cs
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / ".lake/e30"
OUT = WORK / "faults"
SEED = 301
decoder = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64)


def assemble(text):
    with tempfile.TemporaryDirectory() as d:
        source = ".intel_syntax noprefix\n.text\n" + text + "\n"
        subprocess.run(
            ["cc", "-c", "-x", "assembler", "-", "-o", "edit.o"],
            input=source, text=True, cwd=d, check=True)
        subprocess.run(
            ["objcopy", "-O", "binary", "-j", ".text", "edit.o", "edit"],
            cwd=d, check=True)
        return (Path(d) / "edit").read_bytes()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dis(code, pc):
    ins = list(decoder.disasm(code, pc))
    assert sum(i.size for i in ins) == len(code)
    return [f"{i.address:x} {i.mnemonic} {i.op_str}".rstrip() for i in ins]


def trials():
    # Instructions use virtual addresses in the original links. Each replacement
    # is one or more entire instructions with the exact same total byte length.
    def op(start, end, text):
        return (start, end, assemble(text), "code")

    def lut(addr, value):
        return (addr, addr+1, bytes([value]), "data")

    yield "used", "packed", "bad", "Select the upper half twice for mask 0001", [
        lut(0x40300c, 1)]
    yield "unused", "packed", "valid", "Change the last uncommitted dword selector for mask 0001", [
        lut(0x403013, 6)]
    yield "wide", "packed", "bad", "Expand words instead of bytes in group 1", [
        op(0x401c94, 0x401c9a, "vpmovzxwd ymm3,[r9+r10*8]")]
    yield "scale", "packed", "bad", "Use a four-byte stride in the byte table", [
        op(0x401c94, 0x401c9a, "vpmovzxbd ymm3,[r9+r10*4]")]
    yield "repeat", "packed", "bad", "Add group 2 twice and drop group 3", [
        op(0x401d0e, 0x401d12, "vpaddq ymm2,ymm2,ymm2")]
    yield "count", "packed", "outside", "Start main loop with a nonzero count", [
        op(0x401c6b, 0x401c6d, "mov eax,ecx")]
    yield "tail", "packed", "outside", "Change the predicate in the scalar remainder", [
        op(0x401dbc, 0x401dc0, "test r11b,2")]

    # Replace a redundant dependency-breaking clear before POPCNT in dword.
    # The subsequent POPCNT overwrites all 64 bits by zero extension.
    for name, category, change, reason in [
        ("previous", "bad", "mov [rdx-1],al", "Write one byte before the output"),
        ("scratch", "valid", "mov [rdx+rax*8],al", "Write inside the upcoming full store"),
        ("partial", "bad", "xor sil,sil", "Destroy the low byte of n, live at handoff"),
        ("independent", "valid", "mov r11d,eax", "Replace a dead zero with another dead value"),
    ]:
        yield name, "dword", category, reason, [op(0x401c94, 0x401c97, change)]
    yield "stride", "dword", "bad", "Stride 16 bytes in a table of 32-byte rows", [
        op(0x401c9c, 0x401ca0, "shl r10d,4")]

    # Preserve both the contributing values and count while swapping the first
    # pair of mask bits and the second pair. POPCNT commutes with a five-bit
    # left shift of a four-bit mask. With n <= 131072 the cursor fits in 32 bits.
    for imm, name, category, reason in [
        (0x4e, "swap", "bad", "Swap adjacent mask bits with the correct table"),
        (0xe4, "identity", "valid", "Identity shuffle and count the shifted mask"),
    ]:
        yield name, "AD1", category, reason, [op(0x401c89, 0x401cb5, f"""
            vblendvpd ymm3,ymm5,ymm1,ymm2
            vpshufd ymm2,ymm2,{imm}
            vmovmskpd edx,ymm2
            vpaddq ymm0,ymm0,ymm3
            shl edx,5
            vmovdqa ymm4,[r8+rdx]
            vpermd ymm4,ymm4,ymm1
            vmovdqu [rcx+rax*8],ymm4
            popcnt edx,edx
            add eax,edx
        """)]
    yield "advance", "AD1", "bad", "Use group 1 count again for group 2", [
        op(0x401ccd, 0x401cd0, "mov r9d,r9d"),
        op(0x401ce3, 0x401ce8, "nop; nop; nop; nop; nop")]
    yield "rename", "AD1", "valid", "Rename the row and permuted vector in one group", [
        op(0x401c9d, 0x401cad, """
            vmovdqa ymm6,[r8+rdx]
            vpermd ymm6,ymm6,ymm1
            vmovdqu [rcx+rax*8],ymm6
        """)]
    yield "handoff", "AD1", "outside", "Reduce the low accumulator twice", [
        op(0x401d6c, 0x401d72, "vextracti128 xmm1,ymm0,0")]

    yield "flags", "06d72e", "bad", "Same live integers but overwrite flags before JBE", [
        op(0x401e63, 0x401e71, """
            lea r10,[rcx+32]
            cmp r10,rsi
            add rcx,16
            mov r10,rcx
        """)]
    yield "signs", "06d72e", "valid", "Extract signs from the comparison mask", [
        op(0x401d9f, 0x401da3, "vmovmskpd r9d,ymm4")]
    yield "mixed", "06d72e", "bad", "Use sum of groups 2 and 3 as group 4 permute input", [
        op(0x401e43, 0x401e48, "vpermd ymm2,ymm5,ymm2")]
    yield "half", "06d72e", "bad", "Break the high-half index in mask 0001", [
        lut(0x40300d, 0)]

    yield "reorder", "b14b0b", "valid", "Load group 2 before storing group 1", [
        op(0x401da6, 0x401db3, """
            vmovdqu ymm2,[rdi+32]
            vmovdqu [rdx+rax*8],ymm6
            add rax,rcx
        """)]
    yield "blend", "b14b0b", "bad", "Use original signs instead of shifted signs for the sum", [
        op(0x401d8d, 0x401d93, "vblendvpd ymm4,ymm0,ymm2,ymm2")]
    yield "limit", "b14b0b", "bad", "Exit early for exactly eight words remaining", [
        op(0x401de5, 0x401de9, "cmp rsi,9")]
    yield "next", "b14b0b", "bad", "Hand off the prior group as remaining input", [
        op(0x401ddd, 0x401de1, "add rdi,32")]

    yield "spare", "MD1", "valid", "Change only unused upper selector bits in a used lane", [
        lut(0x403040, 0x80)]
    yield "index", "MD1", "bad", "Load group 1 again instead of group 2", [
        op(0x401cc9, 0x401ccf, "vmovdqu ymm3,[rdi+rcx*8]; nop")]
    yield "merge", "MD1", "bad", "Add 32-bit halves independently instead of 64-bit lanes", [
        op(0x401cc5, 0x401cc9, "vpaddd ymm1,ymm3,ymm1")]


def caller(path):
    return subprocess.run([path, "check", str(SEED)], timeout=3).returncode


def pair(name, parent, category, reason, spans):
    origin = WORK / f"links/{parent}.0"
    hint = json.loads((WORK / f"hints/{parent}.0").read_text())
    start, end = hint["header"], hint["back"]
    data = bytearray(origin.read_bytes())
    image = ELFFile(io.BytesIO(data))
    original = digest(data)
    record = dict(name=name, parent=parent, classification=category, reason=reason,
                  original=original)
    (work,) = image.get_section_by_name(".symtab").get_symbol_by_name("work")
    base = work["st_value"]
    (loc,) = image.address_offsets(base)
    body = data[loc:loc+end-base+15]
    boundaries = {i.address for i in decoder.disasm(body, base)}
    assert start in boundaries and end in boundaries
    edits = []
    for a, b, code, kind in spans:
        assert b-a == len(code)
        (off,) = image.address_offsets(a, b-a)
        prev = data[off:off+len(code)]
        assert prev != code
        item = dict(addr=hex(a), field=kind, before=prev.hex(), after=code.hex())
        if kind == "code":
            assert (start <= a < b <= end) == (category != "outside")
            if category == "outside":
                assert b <= start or a > end
            else:
                assert a in boundaries and b in boundaries
            item["original"] = dis(prev, a)
            item["replacement"] = dis(code, a)
        else:
            assert hint["table"] <= a < hint["table"] + 8*16*4
        edits.append(item)
        data[off:off+len(code)] = code
    assert digest(origin.read_bytes()) == original
    record.update(mutant=digest(data))
    dest = OUT / (name + ".0")
    dest.write_bytes(data)
    dest.chmod(0o755)
    rc = caller(dest)
    print(name, parent, rc)
    return record, dict(edits=edits, caller=rc)


def main():
    if not __debug__:
        raise RuntimeError("Python assertions required")
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    start = time.monotonic()
    OUT.mkdir(exist_ok=True, parents=True)
    parents = {}
    details = {}
    rows = []
    for k, p, c, why, edits in trials():
        assert k not in details
        if p not in parents:
            parents[p] = caller(WORK / f"links/{p}.0")
            assert parents[p] == 0
        row, details[k] = pair(k, p, c, why, edits)
        rows.append(row)
    assert len(set(r["mutant"] for r in rows)) == len(rows)
    for r in rows:
        k = r["name"]
        rc = details[k]["caller"]
        if r["classification"] == "valid" or k in ("flags", "limit"):
            assert rc == 0, k
        else:
            assert rc in (-11, 11, 12, 13), (k, rc)
    print("wall", time.monotonic()-start)
    f = ROOT / "manifest.csv"
    buff = io.StringIO()
    writer = csv.DictWriter(buff, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    out = {f: buff.getvalue(), ROOT / "evidence.json": json.dumps(
        dict(compiler="cc", decoder=cs.__version__, parent_results=parents,
             seed=SEED, cases=details), indent=2) + "\n"}
    for path, text in out.items():
        if sys.argv[1:] == ["record"]:
            path.write_text(text)
        else:
            assert path.read_text() == text, path


if __name__ == "__main__":
    main()
