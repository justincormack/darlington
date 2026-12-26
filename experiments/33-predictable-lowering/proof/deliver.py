"""Common decoding, region designation and receipt binding. Run with assertions."""
import sys, subprocess, time, os, re, hashlib, json, random, tempfile, concurrent.futures as cf
from pathlib import Path
import capstone as cs, elftools
from elftools.elf.elffile import ELFFile
R=Path(__file__).resolve().parent
D=R/'data'
K=R.parents[1]/'32-vector-semantics/kernel'
W=R.parents[2]/'.lake/e33/proof'
W.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(R.parents[1]/'23-property-discovery'))
import session as cli
cli.WORK=W
assert __debug__
keys=[a+b for a in 'BCT' for b in 'HEI']
def file(k,p):return W.parent/'build'/(k+'baseR3')/(str(p)+'.so')
def read(k):return cli.read(D/(k+'.json.gz'))
def write(k,data):cli.write(D/(k+'.json.gz'),data)
def h(f):return cli.sha(f.read_bytes())
def output(*cmd,**kw):return subprocess.check_output(cmd,text=True,**kw)
def decode(f):
    with f.open('rb') as fp:
        e=ELFFile(fp)
        assert e['e_type']=='ET_DYN' and e['e_machine']=='EM_X86_64'
        syms=e.get_section_by_name('.symtab')
        funcs={s['st_value']:s['st_size'] for s in syms.iter_symbols() if s['st_info']['type']=='STT_FUNC'}
        start=syms.get_symbol_by_name('work')[0]['st_value']
        pieces=[(s['p_vaddr'],s['p_flags'],s.data()) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
    dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    def data(addr,n,flags):
        a,blob=[(a,b) for a,fl,b in pieces if a<=addr<a+len(b) and fl==flags][0]
        return blob[addr-a:addr-a+n]
    todo=[start]
    rows=[]
    seen=set()
    while todo:
        addr=todo.pop()
        if addr in seen:continue
        seen.add(addr)
        n=funcs[addr]
        raw=data(addr,n,5)
        assert len(raw)==n and n
        ops=list(dis.disasm(raw,addr))
        assert sum(i.size for i in ops)==n
        for i in ops:
            m,s=i.mnemonic,i.op_str
            target=extra=None
            if m=='call' or m.startswith('j'):
                if i.operands[0].type==cs.CS_OP_IMM:
                    target=i.operands[0].imm
                    if m=='call' or not addr<=target<addr+n:todo.append(target)
                    s=str(target-start)
            for o in i.operands:
                if o.type==cs.CS_OP_MEM and i.reg_name(o.mem.base)=='rip':
                    t=i.address+i.size+o.mem.disp
                    extra=[t,data(t,128 if m=='lea' else o.size,4).hex()]
                    assert extra[1]
            rows.append([addr-start,i.address-start,m,s,i.bytes.hex(),extra])
    return start,rows
def region(k,rows):
    ops={'B':['vpshufb'],'C':['vpermd','vpermps'],'T':['call']}[k[0]]
    loops=[(int(s),j) for a,j,m,s,*_ in rows if a==0 and m.startswith('j') and int(s)<j and
            any(b==0 and int(s)<=pc<j and name in ops for b,pc,name,*_ in rows)]
    return list(min(loops,key=lambda t:t[1]-t[0]))
def present(rows):
    return ''.join(f'{i:5} {m} {s}' + ('   ; @'+hex(t[0])+' '+t[1] if t else '')+'\n' for a,i,m,s,raw,t in rows)
def norm(rows):
    return [[a,j,m,re.sub(r'\[rip[^]]*\]','[data]',s),t[1] if t else raw] for a,j,m,s,raw,t in rows]
def tool():
    return Path(output('rustc','--print','target-libdir').strip()).parent/'bin/llc'
def mir(b):
    args=[tool(),'-mcpu=x86-64-v3','-relocation-model=pic','-verify-machineinstrs','-O3','-stop-before=greedy',b,'-o','-']
    output_text=output(*args)
    snippets=re.findall('^body: *\\|[^\\n]*\\n(.*?)^\\.\\.\\.',output_text,re.M|re.S)
    assert snippets
    return '\n'.join(snippets)
def step(k,rows,rg):
    if k[0]!='B':return None
    for a,j,m,s,raw,t in rows:
        if not a and rg[0]<=j<=rg[1] and m=='vpshufb':
            assert re.fullmatch('ymm[0-9]+, ymm[0-9]+, ymm[0-9]+',s) and raw.startswith(('c4','c5'))
            return [j,raw,*map(int,re.findall('[0-9]+',s))]
    raise ValueError('unsupported')
def theorem(q):
    pc,raw,d,t,s=q
    return f"""import Shuffle
open Pop32
theorem atPC{pc} (r : RF) (x : Nat → Q) (l : Nat) (j : Fin 8)
    (ht : r {t} = tab) (hs : r {s} l j < 16) :
    step x r (.shuf {d} {t} {s}) {d} l j = Shuffle33.nibble (r {s} l j) :=
  Shuffle33.applyPhysical r x {d} {t} {s} l j ht hs
"""
def evidence(q):
    pc,raw,d,t,s=q
    return f"""Checked equation for PC {pc} encoding {raw} only. At every qword lane l=0..3 and byte j=0..7, if ymm{t} before this step contains two replicas of the ordered nibble popcounts [pop(0),...,pop(15)] and that byte of ymm{s} before it is <16, the corresponding byte of ymm{d} afterwards is its index byte's four-bit population count. Prove the premises and all surrounding obligations separately."""
def lean(path,*args):
    return output('lean',*args,path.name,cwd=path.parent,env=dict(os.environ,LEAN_PATH=str(W)))
def model():
    for f,name in ((K/'Pop32.lean','Pop32'),(R/'Shuffle.lean','Shuffle')):
        assert not lean(f,'-o',W/(name+'.olean'))
def make(k,source):
    started=time.monotonic()
    b=file(k,0).parent/'post.bc'
    links=[file(k,p) for p in (0,32)]
    dec=[decode(f) for f in links]
    rows=dec[0][1]
    assert norm(rows)==norm(dec[1][1])
    rg=region(k,rows)
    t=time.monotonic()
    m=mir(b)
    u=time.monotonic()
    claim=step(k,rows,rg)
    assert step(k,dec[1][1],rg)==claim
    cert=None
    if claim:
        cert=dict(step=claim,proof=theorem(claim),effect=evidence(claim))
    stamp=dict(source=source,links=list(map(h,links)),bc=h(b),key=k,
        files={p.name:h(p) for p in [K/'Pop32.lean',R/'Shuffle.lean',R/'protocol.md',R/'deliver.py',R/'jobs.py']},
        tools=[h(tool()),cs.__version__,elftools.__version__,output('lean','--version').strip(),sys.version])
    return dict(stamp=stamp,region=rg,decoded=dec,mir=m,cert=cert),dict(decode=t-started,preserve=u-t,bind=time.monotonic()-u)
def replay(k,src,packet):
    start=time.monotonic()
    other,tm=make(k,src)
    assert json.dumps(packet,sort_keys=True)==json.dumps(other,sort_keys=True)
    if packet['cert']:
        f=W/(k+'.lean')
        f.write_text(packet['cert']['proof'])
        assert not lean(f)
    return time.monotonic()-start
def collect(k,src):
    packet,tm=make(k,src)
    tm['check']=replay(k,src,packet)
    write('cases/'+k,packet)
    print(k,packet['region'],tm,flush=True)
    return tm
if __name__=='__main__':
    start=time.monotonic()
    model()
    tm={'model':time.monotonic()-start}
    src=cli.read(D/'source.json')
    if sys.argv[1:] == ['collect']:
        for k in keys:tm[k]=collect(k,src[k])
        cli.write(D/'delivery.json',tm)
    else:
        for k in keys:print(k,replay(k,src[k],read('cases/'+k)))
