"""Run two matched pilot batches. Default mode checks the retained observations."""
from build import build, here, old, sha, meter
from pathlib import Path
import os, tempfile, json, subprocess, sys, statistics, random, time, resource

def expected(seed, k):
    # Independent input runs then split at cap 32.
    runs = ([(1,10)], [(1,11)], [(1,48)], [(1,48),(20+seed%9,48)],
            [(20+seed%9,48),(1,48)], [(321+seed%32,1)])[k]
    z, x, n = 0, seed, 0
    for width, count in runs:
        for _ in range(count):
            for start in range(0,width,32):
                z = (131*z + x + min(width-start,32)) % 2**64
                n += 1
            x += 1
    return n,z

def run(args):
    r=subprocess.run(args,text=True,capture_output=True,check=True)
    return [list(map(int,line.split())) for line in r.stdout.splitlines()], meter.counters(r.stderr)

def sibling():
    ticks=next(row for row in Path('/proc/stat').read_text().splitlines() if row.startswith('cpu13 ')).split()
    return sum(int(ticks[i]) for i in (1,2,3,6,7,8))

def collect():
    os.sched_setaffinity(0,{5})
    os.environ["PATH"]=subprocess.check_output(["lean","--print-prefix"],text=True).strip()+"/bin:"+os.environ["PATH"]
    t=time.monotonic()
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        hashes=build()
        compiled=time.monotonic()
        # Ensure generated driver executes target per iteration in both links.
        for size in (32,64):
            obs,events=run(['./audit'+str(size),'123'])
            assert len(events)==sum(row[2] for row in obs)
        for batch in (340301,340302):
            rng=random.Random(batch)
            for j in range(10):
                seed=rng.randrange(1,1<<24)
                order=rng.sample(['32','64'],2)
                audit={k:run(['./audit'+k,str(seed),'once']) for k in order}
                before=sibling()
                times={k:run(['./bench'+k,str(seed)]) for k in order}
                rows.append(dict(batch=batch,rep=j,seed=seed,order=order,audit=audit,
                                 times=times,siblingTicks=sibling()-before))
        os.chdir(here)
    now=time.monotonic()
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(links=hashes,lean=subprocess.check_output(['lean','--version'],text=True).strip(),
                meter=sha(old/'Meter.c'),cpu=5,buildSec=compiled-t,runSec=now-compiled,
                childCpuSec=usage.ru_utime+usage.ru_stime,rows=rows)

def report(result):
    rows=result['rows']
    for row in rows:
        for size in ('32','64'):
            observed,events=row['audit'][size]
            trial,errors=row['times'][size]
            assert not errors and len(observed)==len(events)==len(trial)==6
            for k,(a,e,t) in enumerate(zip(observed,events,trial)):
                n,z=expected(row['seed'],k)
                assert a[:3]==[k,z,1] and t[:2]==[k,z*t[2] % 2**64] and t[3]>0
                assert t[2]==(3000 if k<3 else 350)
                cap=int(size)
                while cap<n:cap=2*cap+2
                assert e['capacity']==cap and e['pushes']==e['live']==n
                assert not e['mismatch'] and e['copied']==0
                assert (cap>3*n+32)==(size=='64' and k==0)
    print('Sibling activity',sum(bool(row['siblingTicks']) for row in rows))
    for batch in (340301,340302):
        samples=[r for r in rows if r['batch']==batch and r['rep']>0]
        assert len(samples)==9
        for k in range(6):
            series=[[r['times'][size][0][k][3]/r['times'][size][0][k][2] for size in ('32','64')] for r in samples]
            med=statistics.median
            print(batch,k,*(round(med(s),1) for s in zip(*series)),round(med(b/a for a,b in series),4))
    print(result['buildSec'],result['runSec'],result['childCpuSec'])

if __name__=='__main__':
    if len(sys.argv)==2:
        path=Path(sys.argv[1]).resolve()
        data=collect()
        path.write_text(json.dumps(data,indent=1)+'\n')
    else:
        data=json.loads((here/'raw.json').read_text())
    report(data)
