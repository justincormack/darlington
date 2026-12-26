"""One frontend per source. Keep raw IR, pass traces, linked symbols and costs."""
from author import *
import time,resource,re,gzip,shutil,hashlib
from collections import Counter
from elftools.elf.elffile import ELFFile
import capstone as cs
BUILD=W/'build'
CLEAN='function(sroa,instcombine,simplifycfg)'
M='always-inline,'+CLEAN
PIPES=dict(M=M,R=M+',cgscc(inline),'+CLEAN+',globaldce',F='default<O3>',
           N='verify',S='always-inline,cgscc(inline),globaldce',P=CLEAN)
rust='rustc --edition=2021 --crate-type=lib -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cpanic=abort -Ccodegen-units=1 kernel.rs'.split()
opt=[L/'opt','-mcpu=x86-64-v3','-verify-each']
llc=[L/'llc','-mcpu=x86-64-v3','-relocation-model=pic','-verify-machineinstrs']
def hashfile(p):return cli.sha(p.read_bytes())
def run(d,log,stage,cmd):
    cmd=list(map(str,cmd))
    t=time.perf_counter()
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        p=subprocess.Popen(cmd,cwd=d,stdout=out,stderr=err)
        _,status,u=os.wait4(p.pid,0)
        p.returncode=os.waitstatus_to_exitcode(status)
        wall=time.perf_counter()-t
        out.seek(0);err.seek(0)
        a,b=out.read().decode(),err.read().decode()
    log.append(dict(stage=stage,cmd=cmd,rc=p.returncode,wall=wall,cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss,err=b))
    if p.returncode:raise ValueError(b[:300])
    return a
def ir(d,log,f):
    s=run(d,log,'inspect',[L/'llvm-dis',f,'-o','-'])
    return dict(text=s,sha=hashfile(d/f),defs=len(re.findall('^define ',s,re.M)),
        calls=sum('call ' in v and '@llvm.' not in v and not v.lstrip().startswith(';') for v in s.splitlines()),
        alloca=s.count(' alloca '),aggregate=len(re.findall(r' alloca [\[{%]',s)),size=(d/f).stat().st_size)
def frontend(d,log,rep):
    if rep=='H':cmd=[*rust,'-Cno-prepopulate-passes','--emit=llvm-bc','-o','input.bc']
    elif rep=='E':cmd='clang-19 -march=x86-64-v3 -O3 -fPIC -Xclang -disable-llvm-passes -emit-llvm -c kernel.c -o input.bc'.split()
    else:cmd=[L/'llvm-as','kernel.ll','-o','input.bc']
    run(d,log,'front',cmd)
def inspect(f):
    with f.open('rb') as src:
        elf=ELFFile(src)
        fun={}
        dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
        for sym in elf.get_section_by_name('.symtab').iter_symbols():
            if sym['st_info']['type']!='STT_FUNC' or not sym['st_size']:continue
            sec=elf.get_section(sym['st_shndx'])
            i=sym['st_value']-sec['sh_addr']
            raw=sec.data()[i:i+sym['st_size']]
            rows=[[p.address,p.mnemonic,p.op_str] for p in dis.disasm(raw,sym['st_value'])]
            fun[sym.name]=dict(rows=rows,addr=sym['st_value'],size=len(raw),bytes=raw.hex())
        assert 'work' in fun
        return dict(sha=hashfile(f),text=elf.get_section_by_name('.text')['sh_size'],functions=fun)
def link(d,log):
    links={}
    for p in (0,32):
        run(d,log,'link',['ld','-shared','-z','defs','-z','noexecstack','-Bsymbolic','--build-id=none','-Ttext',hex(8192+p),'leaf.o','-o',str(p)+'.so'])
        links[str(p)]=inspect(d/(str(p)+'.so'))
    return links
def normalize(d,log,pipe):
    run(d,log,'middle',opt+['-passes='+PIPES[pipe],'-debug-pass-manager','input.bc','-o','post.bc'])
def lower(d,log,back):
    args=['-O0'] if back=='0' else ['-O3']+(['-regalloc=basic'] if back=='b' else [])
    run(d,log,'backend',llc+args+['-debug-pass=Arguments','-filetype=obj','post.bc','-o','leaf.o'])
def reference(d,log):
    run(d,log,'rust',rust+['--emit=obj','-o','leaf.o'])
def build(src,modes,record=True):
    label=src.stem
    if label.endswith('even'):label='D'+label[1:2]+'base'
    rep=label[1]
    root=BUILD/label
    root.mkdir(parents=True,exist_ok=True)
    name='kernel.'+ext[rep]
    shutil.copyfile(src,root/name)
    a=dict(source=hashfile(src),front=[],cases={},modes=modes)
    try:
        frontend(root,a['front'],rep)
        a['input']=ir(root,a['front'],'input.bc')
    except Exception as e:a['error']=str(e)
    for mode in modes:
        key=label+mode
        d=BUILD/key
        d.mkdir(exist_ok=True)
        log=[]
        c=a['cases'][key]=dict(log=log)
        try:
            if mode=='Rust':
                shutil.copy(root/name,d/name)
                reference(d,log)
            else:
                assert 'input' in a,a.get('error')
                shutil.copy(root/'input.bc',d/'input.bc')
                normalize(d,log,mode[0])
                c['post']=ir(d,log,'post.bc')
                lower(d,log,mode[1])
            c['object']=hashfile(d/'leaf.o')
            c['links']=link(d,log)
        except Exception as e:
            c['failure']=str(e)
            print(key,'failed',str(e)[:110],flush=True)
    if record:cli.write(D/'build'/(label+'.json.gz'),a)
    print(label,len(a['cases']),flush=True)
    return a
def primary(p):
    return build(p,['R3']+(['Rust'] if p.stem[1]=='H' else [])+['M3','F3','M0','R0','F0'])
if __name__=='__main__':
    for x in sys.argv[1:]:primary(next(SRC.glob(x+'.*')))
