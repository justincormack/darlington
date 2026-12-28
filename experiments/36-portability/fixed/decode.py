"""Cross-check GNU objdump boundaries, bytes and direct targets against Capstone."""
import re
import subprocess
import sys
from pathlib import Path
import capstone as cs
from triton import ARCH, Instruction, TritonContext
from audit import extract
from armcheck import decode


def crosscheck(exe):
    isa = exe.parent.name
    arm = isa == 'arm64'
    objdump = 'aarch64-linux-gnu-objdump' if arm else 'objdump'
    symbols = extract(exe.read_bytes(), isa)
    cs_x86 = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64)
    cs_x86.detail = True
    total, count = 0, 0
    for name, (start, body) in symbols.items():
        code = list(decode(start, body).values()) if arm else list(cs_x86.disasm(body, start))
        context = TritonContext(ARCH.AARCH64 if arm else ARCH.X86_64)
        listing = subprocess.check_output([objdump, '-wd', '--disassemble='+name, exe], text=True)
        lines = [line.strip() for line in listing.splitlines() if re.match(r'^\s*[0-9a-f]+:\s', line)]
        assert sum(i.size for i in code) == len(body) and len(code) == len(lines)
        calls = []
        for i, line in zip(code, lines):
            addr, data, *args = line.split('\t')
            assert int(addr[:-1], 16) == i.address
            raw = bytes.fromhex(data)
            assert (raw[::-1] if arm else raw) == bytes(i.bytes)
            # Coverage probe only. Semantic checks start again at each entry.
            ins = Instruction(i.address, bytes(i.bytes))
            assert context.processing(ins) == 0 and ins.getSize() == i.size
            is_call = i.mnemonic in ('call', 'bl')
            if is_call or i.group(cs.CS_GRP_JUMP):
                target = i.operands[-1]
                assert target.type == cs.CS_OP_IMM
                assert int(re.search(r'\b([0-9a-f]+) <', ' '.join(args))[1], 16) == target.imm
                if is_call:
                    calls.append(target.imm)
                else:
                    assert target.imm in {j.address for j in code}
        assert calls == ([symbols['poly'][0]] if name == 'client' else [])
        print(exe, name, hex(start), len(body), len(code), [hex(pc) for pc in calls],
              ' '.join(sorted({i.mnemonic for i in code})))
        total += len(body)
        count += len(code)
    print(exe, 'total', total, count, 'ELF bytes', exe.stat().st_size)


for file in sys.argv[1:]:
    crosscheck(Path(file))
