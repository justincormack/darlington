import sys,os,time,hashlib,json,subprocess,tempfile,shutil,concurrent.futures as cf
from pathlib import Path
import capstone as cs
from elftools.elf.elffile import ELFFile
R=Path(__file__).resolve().parent
D=R/'data'
W=R.parents[1]/'.lake/e32'
sys.path.append(str(R.parent/'23-property-discovery'))
import session as cli
cli.WORK=W
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(a):return sha(json.dumps(a,sort_keys=True).encode())
def path(k,p=0):
    if k.startswith('!'):return W/'faults'/(k[1:]+'.so')
    return (W.parent/'e31' if k in ('R1','R3') else W/'corpus')/k/f'{p}.so'
def decode(file):
    with open(file,'rb') as f:
        elf=ELFFile(f)
        table=elf.get_section_by_name('.symtab')
        s,=table.get_symbol_by_name('worker') or table.get_symbol_by_name('work')
        sec=elf.get_section(s['st_shndx'])
        a=s['st_value']
        b=a-sec['sh_addr']
        raw=sec.data()[b:b+s['st_size']]
        regions=[(x['sh_addr'],x.data()) for x in elf.iter_sections() if x['sh_flags']&3==2 and x['sh_type']=='SHT_PROGBITS']
    dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    code={i.address:i for i in dis.disasm(raw,0)}
    assert code and sum(i.size for i in code.values())==s['st_size']
    return code,a,regions
def loops(c):
    return [(p.operands[0].imm,j) for j,p in c.items() if p.mnemonic.startswith('j') and p.operands[0].type==cs.CS_OP_IMM and p.operands[0].imm<j and
        any('ymm' in v.op_str for i,v in c.items() if p.operands[0].imm<=i<=j)]
def listing(f):
    c,a,regs=decode(f)
    rows=[]
    for pc,v in c.items():
        extra=''
        for op in v.operands:
            if op.type==cs.CS_OP_MEM and v.reg_name(op.mem.base)=='rip':
                addr=a+pc+v.size+op.mem.disp
                for start,data in regs:
                    if start<=addr<start+len(data):extra='  ; '+data[addr-start:addr-start+op.size].hex()
        rows.append([pc,v.mnemonic,v.op_str+extra])
    return rows
if __name__=='__main__':
    for k in sys.argv[1:]:
        for p in (0,32):
            c,a,r=decode(path(k,p))
            print(k,p,loops(c),[row for row in listing(path(k,p)) if ';' in row[2]][:3])
