"""Experiment 07. Reuse the 06 service CLI, wire generator and oracle."""
import csv
import os
from pathlib import Path
import random
import subprocess
import sys
from collections import defaultdict
from statistics import mean, median

HERE = Path(__file__).resolve().parent
GRID = HERE.parent/'06-rust-grid'
sys.path.insert(0, str(GRID))
import bench
from bench import SCOPES, run, verify, wire
from build import CPU, sha

DATA = run.DATA = HERE/'data'
P = run.ROOT/'.lake/rust07'
KEY = 'caller width stride mode queries left streams'
CALLERS = ['early','required','audit']
VARIANTS = {'decode':['idiomatic','borrowed']}


def jobs(stage):
    for caller in CALLERS:
        for w in [512,4095]:
            for s in [1,16]:
                for mode in ['scan','distinct','mixed']:
                    yield caller,w,s,mode,8 if mode=='scan' else 0,0,1
        for w,s,q in [(257,13,4),(1536,5,7),(8191,2,3)]:
            yield caller,w,s,'mixed',q,1,1


def build(stage):
    P.mkdir(parents=True,exist_ok=True)
    command = ['cargo','build','--release','--locked','--offline','--features','selection']
    subprocess.run(command,cwd=GRID,check=True)
    exe = bench.RUST
    (P/(stage+'.asm')).write_text(run.output('objdump','-Cd',exe))
    with (DATA/(stage+'-build.txt')).open('w') as f:
        print(*command,file=f)
        print(sha(exe),exe.stat().st_size,'bytes, CPU',CPU,file=f)
        for k in ['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','LD_PRELOAD','GLIBC_TUNABLES',
                  'MALLOC_TRIM_THRESHOLD_','MALLOC_MMAP_THRESHOLD_']:
            print(k,os.getenv(k),file=f)
        for cmd in [('rustc','-vV'),('cargo','-V'),('ldd','--version'),('uname','-srm'),('lscpu',)]:
            print(run.output(*cmd,cwd=GRID).strip(),file=f)
        for line in run.output('nm','-CS',exe).splitlines():
            if 'activity_grid' in line and ('borrowed::' in line or 'idiomatic::' in line
                                            or line.endswith('activity_grid::decode')):
                print(line,file=f)
    bench.check(VARIANTS[stage],stage)

    # Same generic entry points with an extra allocator-only command.
    driver = (GRID/'src/main.rs').read_text()
    marker = '    if count == "test" {'
    assert driver.count(marker)==1
    driver = driver.replace(marker,'    if count == "probe" {return probe::<G>(c,wire);}\n'+marker)
    (P/'probe.rs').write_text(driver+(GRID/'counters.rs').read_text())
    lib = exe.parent
    run.output('rustc','--edition=2024','-O','--cfg','feature="selection"',P/'probe.rs',
               '--extern',f'activity_grid={lib}/libactivity_grid.rlib','-L',lib/'deps',
               '-o',P/'alloc',cwd=GRID)


def digest(k):
    caller,w,s,mode,q,left,streams = k
    return verify.reference(w,s,mode,q,left,caller=='audit')*streams & verify.MAX


def measure(stage):
    build(stage)
    cases = list(jobs(stage))
    probes = []
    for k in cases:
        caller,w,s,mode,q,left,streams = k
        for v in VARIANTS[stage]:
            cmd = [P/'alloc',v,'direct',caller,str(w),str(q),str(left),'probe']
            obs = list(map(int,subprocess.check_output(cmd,input=wire(w,s,mode)).split()))
            assert obs[-1]==digest(k)
            probes.append([*k,v,*obs])
    run.save(stage+'-alloc',KEY+' variant requests bytes peak_live digest',probes)
    rng = random.Random(707)
    before = bench.cpu()
    rows = []
    for r in range(14):
        rng.shuffle(cases)
        for k in cases:
            caller,w,s,mode,q,left,streams = k
            reps = 12 if w<1500 else 4
            names = VARIANTS[stage].copy()
            rng.shuffle(names)
            for v in names:
                values = bench.rust(v,'direct',caller,w,q,left,wire(w,s,mode),reps)
                assert values[-1]==digest(k)*reps & verify.MAX
                rows.append([*k,v,r,reps,*values])
    ticks = []
    for core,after in bench.cpu().items():
        d = [a-b for a,b in zip(after,before[core])]
        ticks.append([core,sum(d),d[3],1-d[3]/sum(d)])
    run.save(stage+'-cpu','core ticks idle busy',ticks)
    run.save(stage,KEY+' variant round reps '+' '.join(SCOPES)+' digest',rows)


def analyse(stage):
    cases = list(jobs(stage))
    variants = VARIANTS[stage]
    data = defaultdict(list)
    with (DATA/(stage+'.csv')).open() as f:
        for row in csv.DictReader(f):
            k = tuple(row[x] if x in ['mode','caller'] else int(row[x]) for x in KEY.split())
            reps = int(row['reps'])
            assert k in cases and row['variant'] in variants and reps>0
            assert int(row['digest'])==digest(k)*reps & verify.MAX
            assert int(row['total'])>=sum(int(row[x]) for x in SCOPES[1:])
            for x in SCOPES:
                samples = data[k,row['variant'],x]
                assert len(samples)==int(row['round'])
                samples.append(int(row[x])/reps/k[-1])

    def summary(keys,v):
        def times(name):
            return [mean(r) for r in zip(*(data[k,name,'total'][5:] for k in keys),strict=True)]
        return [*[mean(median(data[k,v,x][5:]) for k in keys) for x in SCOPES],
                *run.ratio(times(v),times(variants[0]))]

    groups = defaultdict(list)
    cells = []
    for k in cases:
        caller,w,s,mode,q,left,streams = k
        groups[caller,'repeat06' if left else mode,streams].append(k)
        for v in variants:
            cells.append([*k,v,*summary([k],v)])
    header = ' variant '+' '.join(SCOPES)+' ratio lo hi'
    run.save(stage+'-cells',KEY+header,cells)
    rows = [[*g,len(keys),v,*summary(keys,v)] for g,keys in groups.items() for v in variants]
    run.save(stage+'-mix','caller reports streams cases'+header,rows)
    print(stage,len(cases)*len(variants)*14,'timed batches verified')


if __name__=='__main__':
    stage = sys.argv[1]
    if '--analyse' not in sys.argv:
        measure(stage)
    analyse(stage)
