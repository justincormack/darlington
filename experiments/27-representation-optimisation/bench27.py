"""Shared trial command. All commands run in the packet directory."""
from pathlib import Path
import hashlib,json,os,re,statistics,subprocess,time,sys,resource

EXT={'H':'rs','M':'ll','A':'s','S':'s','T':'s'}
def sha(b):return hashlib.sha256(b).hexdigest()
def run(d,*args,limit=8):
    r=subprocess.run(args,cwd=d,capture_output=True,text=True,timeout=limit)
    if r.returncode:
        raise ValueError(f'{args[0]} exit {r.returncode}: '+(r.stdout+r.stderr)[-1200:])
    return r.stdout
def command(ext):
    f='kernel.'+ext
    if ext=='rs':
        return ['rustc','--edition=2021','--crate-type=lib','--emit=obj','-Ctarget-cpu=x86-64-v3','-Copt-level=3','-Cpanic=abort','-Ccodegen-units=1',f,'-o','kernel.o']
    if ext=='ll':
        return [str(Path(subprocess.check_output(['lean','--print-prefix'],text=True).strip())/'bin/clang'),'-march=x86-64-v3','-Wno-override-module','-O3','-c',f,'-o','kernel.o']
    return ['cc','-march=x86-64-v3','-c',f,'-o','kernel.o']
def link(d,pad=0):
    (d/'pad.s').write_text(f'.text\n.fill {pad},1,0x90\n.section .note.GNU-stack,"",@progbits\n')
    run(d,'cc','-no-pie','pad.s','kernel.o','driver.o','abi.o','-o','program')
def build(d,arm):
    ext=EXT[arm]
    src=(d/('kernel.'+ext)).read_text()
    if re.search(r'\b(?:asm|global_asm|include|include_bytes|include_str)\b',src):raise ValueError('representation restriction')
    cmd=command(ext)
    run(d,*cmd)
    undefined=run(d,'nm','-u','kernel.o').splitlines()
    for l in undefined:
        if l.split()[-1] not in ('memcpy','memset','memmove','_GLOBAL_OFFSET_TABLE_'):raise ValueError(l)
    obj=run(d,'objdump','-d','--no-show-raw-insn','-Mintel','kernel.o')
    if re.search(r'\b(?:int|syscall|sysenter|rdtsc|rdtscp|cpuid|xsave|zmm\d+)\b',obj):raise ValueError('unsupported instruction')
    if not re.search(r' T work$',run(d,'nm','-g','kernel.o'),re.M):raise ValueError('missing work')
    link(d)
    return dict(cmd=cmd,obj=sha((d/'kernel.o').read_bytes()),bin=sha((d/'program').read_bytes()))
def validate(d,seed):
    run(d,'./program','check',str(seed),limit=4)
def sample(d,seed,rounds):
    raw=run(d,'./program',str(rounds),str(seed),limit=8)
    return [[int(k),int(f),int(t),int(c)] for k,f,t,c in (l.split() for l in raw.splitlines())]
def times(rows):return [statistics.median(t/c for k,f,t,c in rows if k==i) for i in range(4)]
def trial(d):
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    task,arm,seed=json.loads((d/'job.json').read_text())
    origin=float((d/'origin').read_text())
    start=time.monotonic()
    src=(d/('kernel.'+EXT[arm])).read_text()
    a=dict(src=src,elapsedStart=start-origin,ok=False)
    try:
        a.update(build(d,arm))
        a['built']=time.monotonic()-start
        if arm=='T':
            from check27 import check
            t=time.monotonic()
            a['check']=check(d/'kernel.o',d/'interface.json')
            a['checkWall']=time.monotonic()-t
            print(a['check']['result'],a['check']['reason'])
        validate(d,seed)
        a['valid']=True
        a['rows']=sample(d,seed,5)
        a['ns']=times(a['rows'])
        a['score']=statistics.geometric_mean(a['ns'])
        a['ok']=arm!='T' or a['check']['result']=='accepted'
        print('class ns',a['ns'],'geomean',round(a['score'],2),'eligible',a['ok'])
    except (ValueError,subprocess.TimeoutExpired) as e:
        print(e)
        a['error']=str(e)
    a['elapsed']=time.monotonic()-origin
    print('elapsed',round(a['elapsed'],2))
    with (d/'attempts').open('a') as f:print(json.dumps(a),file=f)
    return a
if __name__=='__main__':trial(Path('.'))
