"""Packet interface. No per-binary recognition or acceptance here."""
from pathlib import Path
import json, io, time
from elftools.elf.elffile import ELFFile
import capstone

def decode(path):
    elf = ELFFile(io.BytesIO(Path(path).read_bytes()))
    (sym,) = elf.get_section_by_name(".symtab").get_symbol_by_name("work")
    start, size = sym['st_value'], sym['st_size']
    def section(name):
        s = elf.get_section_by_name(name)
        return s['sh_addr'], s.data()
    base, text = section('.text')
    ro, data = section('.rodata')
    off = start - base
    blob = text[off:off+size] if size else text[off:]
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    decoder.detail = True
    def const(addr, n):
        assert n >= 0 and 0 <= addr-ro <= len(data)-n
        return data[addr-ro:addr-ro+n]
    return list(decoder.disasm(blob,start)), const

def evaluate(path,hint=None):
    import checker
    t=time.monotonic()
    try:
        out=checker.check(str(path),hint)
        assert out['status'] in ('ok','unknown','wrong')
        json.dumps(out)
    except Exception as e:
        out={'status':'unknown','reason':type(e).__name__+': '+str(e)}
    return dict(result=out,seconds=time.monotonic()-t)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='show':
        for i in decode(sys.argv[2])[0]:
            print(f'{i.address:x} {i.mnemonic} {i.op_str}')
    else:
        for arg in sys.argv[1:]:
            hint=Path(arg+'.json')
            for h in [None]+([json.loads(hint.read_text())] if hint.exists() else []):
                print(arg,bool(h),str(evaluate(arg,h))[:420])
