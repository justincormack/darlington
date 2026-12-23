"""Experiment 07. Reuse the 06 service CLI, wire generator and oracle."""
import csv
import os
from pathlib import Path
import random
import re
import shutil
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
VARIANTS = {'fresh':['idiomatic','borrowed','reused'],
            'decode':['idiomatic','borrowed'],
            'archive':['borrowed','reused'], 'order':['borrowed','reused'], 'thresholds':['borrowed','reused']}


def jobs(stage):
    if stage=='fresh':
        for caller in CALLERS:
            for w,s,q,left in [(769,19,2,1),(2305,4,6,0),(6143,3,1,1)]:
                for mode in ['scan','distinct','mixed']:
                    yield caller,w,s,mode,q,left,8
        return
    if stage in ['archive','thresholds','order']:
        for caller in (['audit'] if stage=='order' else ['audit','required']):
            for w,s,q,left in [(512,1,0,0),(4095,16,0,0),(4095,1,0,0),(8191,2,3,1)]:
                for mode in ['scan','mixed']:
                    for streams in [1,8]:
                        yield caller,w,s,mode,q,left,streams
        return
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
    crate = GRID
    if stage=='order':
        # Perturb only the release order of the fresh control in a private build.
        crate = P/'grid-first'
        crate.mkdir(exist_ok=True)
        for name in ['Cargo.toml','Cargo.lock','rust-toolchain.toml']:
            shutil.copy(GRID/name,crate/name)
        shutil.copytree(GRID/'src',crate/'src',dirs_exist_ok=True)
        lib = crate/'src/lib.rs'
        text = lib.read_text()
        fresh = '    if !REUSE {\n        drop(std::mem::take(saved));\n    }\n'
        drop = '    drop(grid);\n'
        assert text.count(fresh+drop)==1
        lib.write_text(text.replace(fresh+drop,drop+fresh))
    bench.RUST = crate/'target/release/activity-grid'
    subprocess.run(command,cwd=crate,check=True)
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
    driver = driver.replace(marker,'    if let Some(n) = count.strip_prefix("probe") {return probe::<G, REUSE>(c,wire,n.parse().unwrap());}\n'+marker)
    counters = (GRID/'counters.rs').read_text()
    counters = counters.replace('fn probe<G: Grid>(c: Config, wire: &[Vec<u8>])',
                                'fn probe<G: Grid, const REUSE: bool>(c: Config, wire: &[Vec<u8>], n: usize)')
    counters = counters.replace('service::<G, false>(black_box(c), black_box(wire))',
                                'activity_grid::batch::<G, false, REUSE>(black_box(c), black_box(wire), n)')
    (P/'probe.rs').write_text(driver+counters)
    lib = exe.parent
    run.output('rustc','--edition=2024','-O','--cfg','feature="selection"',P/'probe.rs',
               '--extern',f'activity_grid={lib}/libactivity_grid.rlib','-L',lib/'deps',
               '-o',P/'alloc',cwd=GRID)


def digest(k):
    caller,w,s,mode,q,left,streams = k
    return verify.reference(w,s,mode,q,left,caller=='audit')*streams & verify.MAX


def memory_calls(stage):
    """Difference two separate strace runs with one more measured batch."""
    rows = []
    log = P/'memory.log'
    for k in jobs(stage):
        caller,w,s,mode,q,left,streams = k
        selected = mode=='scan' if stage=='fresh' else (w,s,mode) in [(4095,16,'mixed'),(8191,2,'scan')]
        if caller!='audit' or not selected:
            continue
        for v in VARIANTS[stage]:
            for reps in [1,2]:
                cmd = ['strace','-e','brk,mmap,munmap','-o',log,bench.RUST,v,'direct',
                       caller,str(w),str(q),str(left),f'{reps}x{streams}']
                obs = subprocess.check_output(cmd,input=wire(w,s,mode))
                assert int(obs.split()[-1])==digest(k)*reps & verify.MAX
                text = log.read_text()
                breaks = [int(b,16) for b in re.findall(r'^brk.*= (0x[0-9a-f]+)',text,re.M)]
                shrink = [a-b for a,b in zip(breaks,breaks[1:]) if a>b]
                rows.append([*k,v,reps,len(shrink),sum(shrink),text.count('munmap(')])
    run.save(stage+'-memory',KEY+' variant reps shrinks bytes munmaps',rows)


def measure(stage):
    if stage=='thresholds':
        os.environ.update(MALLOC_MMAP_THRESHOLD_='2097152', MALLOC_TRIM_THRESHOLD_='2097152')
    build(stage)
    if stage!='decode':
        memory_calls(stage)
    cases = list(jobs(stage))
    probes = []
    for k in cases:
        caller,w,s,mode,q,left,streams = k
        for v in VARIANTS[stage]:
            cmd = [P/'alloc',v,'direct',caller,str(w),str(q),str(left),f'probe{streams}']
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
            reps = max(1,(12 if w<1500 else 4)//streams)
            names = VARIANTS[stage].copy()
            rng.shuffle(names)
            for v in names:
                values = bench.rust(v,'direct',caller,w,q,left,wire(w,s,mode),f'{reps}x{streams}')
                assert values[-1]==digest(k)*reps & verify.MAX
                rows.append([*k,v,r,reps,*values])
    ticks = []
    for core,after in bench.cpu().items():
        d = [a-b for a,b in zip(after,before[core])]
        ticks.append([core,sum(d),d[3],1-d[3]/sum(d)])
    run.save(stage+'-cpu','core ticks idle busy',ticks)
    run.save(stage,KEY+' variant round reps '+' '.join(SCOPES)+' digest',rows)


def workload(row):
    return tuple(row[x] if x in ['mode','caller'] else int(row[x]) for x in KEY.split())


def analyse(stage):
    cases = list(jobs(stage))
    variants = VARIANTS[stage]
    expected = {(k,v) for k in cases for v in variants}
    with (DATA/(stage+'-alloc.csv')).open() as f:
        for row in csv.DictReader(f):
            k = workload(row)
            expected.remove((k,row['variant']))
            assert int(row['digest'])==digest(k)
            assert int(row['bytes'])>=int(row['peak_live'])>0
    assert not expected
    data = defaultdict(list)
    with (DATA/(stage+'.csv')).open() as f:
        for row in csv.DictReader(f):
            k = workload(row)
            reps = int(row['reps'])
            assert k in cases and row['variant'] in variants and reps>0
            assert int(row['digest'])==digest(k)*reps & verify.MAX
            assert int(row['total'])>=sum(int(row[x]) for x in SCOPES[1:])
            for x in SCOPES:
                samples = data[k,row['variant'],x]
                assert len(samples)==int(row['round'])
                samples.append(int(row[x])/reps/k[-1])

    assert all(len(data[k,v,'total'])==14 for k in cases for v in variants)

    def summary(keys,v):
        def times(name):
            return [mean(r) for r in zip(*(data[k,name,'total'][5:] for k in keys),strict=True)]
        return [*[mean(median(data[k,v,x][5:]) for k in keys) for x in SCOPES],
                *run.ratio(times(v),times(variants[0]))]

    groups = defaultdict(list)
    cells = []
    for k in cases:
        caller,w,s,mode,q,left,streams = k
        groups[caller,'repeat06' if stage=='decode' and left else mode,streams].append(k)
        for v in variants:
            cells.append([*k,v,*summary([k],v)])
    header = ' variant '+' '.join(SCOPES)+' ratio lo hi'
    run.save(stage+'-cells',KEY+header,cells)
    rows = [[*g,len(keys),v,*summary(keys,v)] for g,keys in groups.items() for v in variants]
    run.save(stage+'-mix','caller reports streams cases'+header,rows)
    if stage=='fresh':
        score(cases,variants,data)
    print(stage,len(cases)*len(variants)*14,'timed batches verified')


def score(cases,variants,data):
    # Frozen in NOTES.md. Each choice refers to an already timed concrete call.
    def choice(k,v):
        if v!='static':
            return v
        if k[0]!='early':
            return 'reused'
        return 'idiomatic' if k[3]=='scan' else 'borrowed'

    rows = []
    for caller in ['all',*CALLERS]:
        for mode in ['all','scan','external']:
            keys = [k for k in cases if (caller=='all' or k[0]==caller)
                    and (mode=='all' or (k[3]=='scan')==(mode=='scan'))]
            def samples(k,v):
                return data[k,choice(k,v),'total'][5:]
            def rounds(v):
                return [mean(r) for r in zip(*(samples(k,v) for k in keys),strict=True)]
            costs = {v:mean(median(samples(k,v)) for k in keys) for v in [*variants,'static']}
            best = min(variants,key=costs.get)
            for v,cost in costs.items():
                rows.append([caller,mode,v,len(keys),cost,best,cost/costs[best]-1,
                             *run.ratio(rounds(v),rounds('idiomatic')),
                             *run.ratio(rounds(v),rounds(best))])
    run.save('fresh-score','caller reports variant cases ns best_fixed regret vs_idiomatic lo hi vs_best lower upper',rows)


if __name__=='__main__':
    stage = sys.argv[1]
    if '--analyse' not in sys.argv:
        measure(stage)
    analyse(stage)
