import subprocess as sp, pathlib, os, random, time, statistics, json, sys, hashlib
from pathlib import Path
sys.path.insert(0,'../pilot')
from prove import verify
os.sched_setaffinity(0,{2})
out={}
def run(*args,**kw):
    return sp.check_output(args,text=True,stderr=sp.STDOUT,**kw)
def tick():
    return sum(int(v) for i,v in enumerate(next(l for l in open('/proc/stat') if l.startswith('cpu10 ')).split()[1:]) if i in (0,1,2,5,6,7))
for d in ('B1','B2','B3'):
    arm=Path(d)
    start=float((arm/'start.txt').read_text())
    stages=[float((arm/('R%d.time'%i)).read_text())-start for i in range(3)]
    record=out[d]={'elapsed':stages,'open':float((arm/'open.time').read_text())-float((arm/'open.start').read_text()),'checks':[]}
    for f in ('R0','R1','R2','Open'):
        t=time.monotonic()
        run('lean','-o',f+'.olean',f+'.lean',cwd=d,env=dict(os.environ,LEAN_PATH='.'))
        record['checks'].append(time.monotonic()-t)
    checks=['import Open','open Pilot']
    for k,res in zip(('ok0','ok1','ok2','open_ok'),('rawRun','step rawNorm','step width','step newNorm')):
        checks += [f'example (f : Frame) (h : Admissible f) : Spec f ({res} f) := {k} f h',f'#print axioms {k}']
    audit=run('lean','--stdin',input='\n'.join(checks)+'\n',cwd=d,env=dict(os.environ,LEAN_PATH='.'))
    assert 'sorryAx' not in audit
    record['audit']=audit
    print(d,stages,record['open'])
base=Path('second.S').read_text()
out['proofs']={}
out['timings']=[]
for pad in (0,32):
    files={}
    for name in ('base','B1','B2','B3'):
        src=base if name=='base' else base.replace(Path('newnorm.S').read_text(),(Path(name)/'open.S').read_text().rstrip()+'\n')
        assert name=='base' or src!=base
        src=src.replace('.text','.text\n.balign 32\n.fill %d,1,0x90'%pad,1)
        file=files[name]='open-elf'+str(pad)+name
        run('gcc','-x','assembler-with-cpp','-DEDITED','-c','-','-o','norm.o',input=src)
        run('gcc','-O2','-no-pie','norm.o','bench.c','-o',file)
        out['proofs'][file]=verify(file)
    files['same']=files['base']
    rng=random.Random(31552+pad)
    for rep in range(10):
        seed=str(rng.getrandbits(60))
        t=tick()
        row={name:list(map(int,run('./'+files[name],seed).split())) for name in rng.sample(list(files),len(files))}
        assert len({x[1] for x in row.values()})==1
        out['timings'].append([pad,rep,seed,row,tick()-t])
    for name in files:
        print(pad,name,statistics.median(row[name][0]/row['base'][0] for p,r,s,row,ticks in out['timings'] if p==pad and r))
Path('results.json').write_text(json.dumps(out,indent=1)+'\n')
