"""Build exact links and run an author's local oracle and optional timing trial."""
import sys, subprocess as sp, hashlib, json, time, resource, argparse, os
from pathlib import Path
HERE=Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def cpu():
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime+u.ru_stime

def build(arch,srcs,root):
    out=root/arch
    out.mkdir(exist_ok=True,parents=True)
    cc=arch+'-linux-gnu-gcc'
    target=arch+'-unknown-linux-gnu'
    records=[]
    def run(*cmd):
        c,t=cpu(),time.monotonic()
        sp.run(cmd,cwd=out,check=True,timeout=40)
        records.append([str(cmd[0]).split('/')[-1],round(time.monotonic()-t,5),round(cpu()-c,5)])
    objects=[]
    for name,src in zip(['step','seed','fold','publish'],srcs):
        p=src.resolve()
        obj=name+'.o'
        if p.suffix=='.rs':
            run('rustc','--edition=2021','--crate-name','w'+name,'--target',target,
                '--crate-type=lib','-Cpanic=abort','-O','--emit=obj',p,'-o',obj)
        elif p.suffix=='.S': run(cc,'-c',p,'-o',obj)
        elif p.suffix=='.ll':
            run('opt-19','-mtriple='+target,'-passes=function(instcombine,simplifycfg)',p,'-o',name+'.bc')
            run('llc-19','-mtriple='+target,'-mcpu='+('generic' if arch=='aarch64' else 'x86-64'),
                '-O3','-filetype=obj',name+'.bc','-o',obj)
        elif p.suffix=='.clif':
            run(HERE.parent/'ir/clif/target/debug/clif36',arch,'speed',p,obj)
        else: raise ValueError(p)
        objects.append(obj)
    assert 1<=len(srcs)==len(objects)
    run(cc,'-O3','-DLEVEL='+str(len(objects)-1),'-c',HERE/'client.c',HERE/'driver.c')
    links=[]
    for shift in (0,32):
        run(cc,'-c','-DSHIFT='+str(shift),HERE/'pad.S','-o','pad.o')
        exe='bench'+str(shift)
        run(cc,'-no-pie','-Wl,-z,noexecstack','driver.o','client.o','pad.o',*objects,'-o',exe)
        syms={}
        for row in sp.check_output([arch+'-linux-gnu-nm','-S',out/exe],text=True).splitlines():
            v=row.split()
            if len(v)==4 and v[3] in ['step','seed','fold','publish','accumulate','seeded','add36','inplace']:
                syms[v[3]]=[int(v[0],16),int(v[1],16)]
        links.append(dict(hash=sha(out/exe),symbols=syms))
    assert (links[1]['symbols']['step'][0]-links[0]['symbols']['step'][0])%64==32
    return dict(arch=arch,sources=[sha(s) for s in srcs],objects=[sha(out/o) for o in objects],
                costs=records,links=links)

def execute(exe,arch,seed,reps):
    cmd=[]
    if arch=='aarch64':
        assert reps==0
        cmd=['qemu-aarch64','-cpu','cortex-a53','-L','/usr/aarch64-linux-gnu']
    return sp.check_output([*cmd,exe,str(seed),str(reps)],timeout=25,text=True).strip()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('arch',choices=['x86_64','aarch64'])
    p.add_argument('srcs',nargs='+',type=Path)
    p.add_argument('--reps',type=int,default=0)
    p.add_argument('--cpu',type=int,default=3)
    a=p.parse_args()
    os.sched_setaffinity(0,{a.cpu})
    root=Path('build')
    meta=build(a.arch,a.srcs,root)
    print(json.dumps(meta),flush=True)
    for shift in [0,32]:
        exe=root/a.arch/f'bench{shift}'
        print(shift,execute(exe,a.arch,36180,0))
        if a.reps: print(execute(exe,a.arch,36180,a.reps))
