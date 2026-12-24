"""Run only after all submissions close. No correctness feedback to maintainers."""
from controls import *
import sys

def sessions():
    for row in load(D/'plan.json'):
        d=D/'sessions'/row['id']
        x=load(d/'result.json')
        assert all(x[k]==v for k,v in row.items())
        assert x['sha']==sha(d/'update.rs')
        assert not x['changed']
        if x['edits']:assert x['edits'][-1][1]==x['sha']
        yield x,d

def provenance():
    hashes={}
    for x,d in sessions():
        raw=(W/x['id']/'events').read_text().splitlines()
        thread=json.loads(raw[0])
        assert thread['type']=='thread.started'
        hashes[x['id']]=hashlib.sha256(thread['thread_id'].encode()).hexdigest()
    assert len(set(hashes.values()))==32
    save(D/'threads.json',hashes)

def grade():
    meta=controls()
    assert meta==load(D/'controls.json')
    for x,d in sessions():
        t,k=x['task'],x['id']
        r=build(t,k,(d/'update.rs').read_text())
        print(t,k,r.get('checks',r.get('detail')),flush=True)
        meta[t][k]=r
    if (D/'checks.json').exists():assert meta==load(D/'checks.json')
    else:save(D/'checks.json',meta)
def ticks():
    line=next(x for x in Path('/proc/stat').read_text().splitlines() if x.startswith('cpu12 '))
    return list(map(int,line.split()[1:9]))
def time_jobs():
    os.sched_setaffinity(0,{4})
    meta=load(D/'checks.json')
    rng=random.Random(1836)
    panels=[(t,g) for t in jobs for g in range(2)]
    rows=[]
    binaries={}
    for t,group in meta.items():
        binaries[t]={k:W/'bench'/t/k/'run' for k,m in group.items() if m['ok']}
        for k,f in binaries[t].items():assert sha(f)==group[k]['binary']
    for j in range(10):
        for t,g in rng.sample(panels,len(panels)):
            programs=binaries[t]
            order=rng.sample(sorted(programs),len(programs))
            args=list(map(str,jobs[t][g]))
            ns={}
            digests=set()
            start=ticks()
            for k in order:
                elapsed,h=map(int,sp.check_output([programs[k],*args],timeout=20).split())
                ns[k]=elapsed
                digests.add(h)
            delta=[a-b for a,b in zip(ticks(),start)]
            assert len(digests)==1,(t,g,digests)
            rows.append(dict(task=t,geometry=g,inputs=jobs[t][g],round=j,order=order,ns=ns,
                             hash=digests.pop(),sibling=delta))
        print('round',j,flush=True)
    save(D/'times.json',rows)
if __name__=='__main__':
    for name in sys.argv[1:]:
        {'threads':provenance,'grade':grade,'time':time_jobs}[name]()
