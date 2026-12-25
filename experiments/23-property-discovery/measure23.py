"""After all searches, measure a frozen paired schedule on one core."""
from replay import *

CPU,SIBLING,ORDER=4,12,23485

def sibling():
    line=next(l for l in Path('/proc/stat').read_text().splitlines() if l.startswith(f'cpu{SIBLING} '))
    return [int(v) for v in line.split()[1:9]]

def cases(local=False):
    placed=read(DATA/'placements.json.gz')
    jobs=[]
    for k in [*TASKS,*JOBS]:
        for r in meta(k):
            name=r['id']
            builds=placed[name]['builds'] if name in placed else [r['build']]
            for pad,b in zip(PADS,builds):
                if local:assert sha((OUT/name/binname(pad)).read_bytes())==b['sha']
                if k not in TASKS:jobs.append((name,r['task'],pad))
    return jobs

def schedule_measure(jobs):
    rng=random.Random(ORDER)
    for rep,seed in enumerate(SEEDS['reserve']):
        for name,t,pad in rng.sample(jobs,len(jobs)):
            yield rep,seed,name,t,pad,rng.sample([name,t+'-1'],2)

def verify_runs_layout():
    # The run reference uses executable definitions from Spec.o. Vary
    # those as well as the Solution wrapper. Repair stale preflight links.
    path=DATA/'placements.json.gz'
    placed=read(path)
    info={}
    for key,v in placed.items():
        if '-runs-' not in key and key!='runs-1':continue
        def helpers():
            return [{line.split()[-1]:[int(x,16) for x in line.split()[:2]]
                     for line in run(OUT/key,'nm','-S','--defined-only',binname(pad)).stdout.splitlines()
                     if line.endswith((' l_encode',' l_finishRuns'))} for pad in PADS]
        def varied(positions):
            return all(len({d[f][0]%64 for d in positions})==4 and
                       len({d[f][1] for d in positions})==1 for f in positions[0])
        positions=helpers()
        if not v.get("padBeforeSpec") or not varied(positions):
            sid,i=key.rsplit('-',1)
            _,placed[key]=place(next(r for r in meta(sid) if r['i']==int(i)))
            positions=helpers()
        assert varied(positions),key
        if positions[0]:info[key]=positions
    assert 'l_finishRuns' in info['runs-1'][0]
    write(DATA/'helpers.json',info)
    write(path,placed)

def collect():
    verify_runs_layout()
    os.sched_setaffinity(0,{CPU})
    start=time.monotonic()
    jobs=cases(True)
    print(len(jobs),'pairs per round',flush=True)
    rows=[]
    for rep,seed,name,t,pad,order in schedule_measure(jobs):
        expected=PLAN['sums'][t]['reserve'][str(seed)]
        ticks=sibling()
        times=[]
        for key in order:
            p=run(OUT/key,'./'+binname(pad),str(seed))
            assert not p.stderr
            times.append(check_output(p,expected))
        ticks=[b-a for a,b in zip(ticks,sibling())]
        rows.append(dict(rep=rep,seed=seed,name=name,task=t,pad=pad,order=order,ns=times,ticks=ticks))
        if len(rows)%len(jobs)==0:
            print(time.strftime('%T'),rep,round(time.monotonic()-start,1),'s',flush=True)
    write(DATA/'pairs.json.gz',dict(cpu=CPU,sibling=SIBLING,shuffle=ORDER,rows=rows,elapsed=time.monotonic()-start))

if __name__=='__main__':collect()
