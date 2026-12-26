"""Public build and measurement commands, also imported by the evaluator."""
import hashlib, json, math, os, random, resource, statistics as st, subprocess, sys, time
from pathlib import Path
FLAGS=['--edition=2021','-Ctarget-cpu=native','-Ccodegen-units=1','-Cpanic=abort','-Cdebug-assertions=off','-Coverflow-checks=off','-Clto=off','-Awarnings']
def sha(data):
    return hashlib.sha256(data).hexdigest()
def execute(d,args,cpu):
    def usage():
        u=resource.getrusage(resource.RUSAGE_CHILDREN)
        return u.ru_utime+u.ru_stime
    start=time.time()
    c=usage()
    p=subprocess.run(['taskset','-c',str(cpu),*args],cwd=d,text=True,capture_output=True,timeout=30)
    r=dict(args=args,start=start,wall=time.time()-start,cpu=usage()-c)
    if p.returncode:raise ValueError((args,p.returncode,p.stderr[-800:],p.stdout[-300:]))
    return p.stdout,r
def build(d,opt,cpu,probe=False,pad=0):
    task=(d/'task').read_text()
    flags=FLAGS+['--cfg',task]+(['--cfg','probe'] if probe else [])
    lib='libengine.rlib'
    exe='probe' if probe else 'bench'
    _,cc=execute(d,['rustc','--crate-type=rlib',*flags,'-Copt-level='+str(opt),'engine.rs','-o',lib],cpu)
    args=['rustc',*flags,'-Copt-level=3','--extern','engine='+lib,'bench.rs','-o',exe]
    if pad:
        # A non-allocating linker input shifts placement. Always inspect addresses.
        args+=['-Clink-arg=-Wl,--section-start=.text='+hex(pad)]
    _,ld=execute(d,args,cpu)
    return dict(cc=cc,ld=ld,binary=sha((d/exe).read_bytes()),source=sha((d/'candidate.rs').read_bytes()))
def ticks(cpu):
    line=Path('/proc/stat').read_text().splitlines()[cpu+9].split()
    a=list(map(int,line[1:9]))
    return sum(a)-sum(a[3:5])
def run(d,cpu,seed,rounds=3,classes=range(4),inner=1,probe=False,order=0):
    classes=list(classes)
    random.Random(seed+order).shuffle(classes)
    busy=ticks(cpu)
    exe='./probe' if probe else './bench'
    raw,c=execute(d,[exe,str(seed),str(rounds),str(inner),*map(str,classes)],cpu)
    rows=[list(map(int,l.split())) for l in raw.splitlines()]
    assert len(rows)==len(classes)*(1 if probe else rounds+1)
    c.update(busy=ticks(cpu)-busy,rows=rows)
    if not probe:c['ns']={str(k):st.median(dt/inner for j,i,dt in rows if j==k and i>0) for k in classes}
    return c
def score(row):
    return st.geometric_mean(row['ns'].values())
def submit(src,opt,path):
    d=Path('.')
    start=time.time()
    rec=dict(start=start,opt=opt,src=src,source=sha(src.encode()),path=path)
    cpu=min(os.sched_getaffinity(0))
    (d/'candidate.rs').write_text(src)
    try:
        rec['build']=build(d,opt,cpu)
        execute(d,['./bench'],cpu)
        rec['run']=run(d,cpu,int((d/'seed').read_text()))
        print(path,opt,'ns',rec['run']['ns'],'score',round(score(rec['run'])))
    except Exception as e:
        rec['error']=str(e)
        print(str(e)[-850:])
    rec['end']=time.time()
    with open('attempts','a') as f:print(json.dumps(rec),file=f)
if __name__=='__main__':
    path=sys.argv[1]
    submit(Path(path).read_text(),int(sys.argv[2]) if len(sys.argv)>2 else 3,path)
