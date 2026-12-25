"""Frozen nominations, paired held-out timings. Include exploratory controls separately."""
from replay24 import *
from follow import EXTRA

CPU,SIBLING=4,12

def sibling():
    line=next(l for l in Path('/proc/stat').read_text().splitlines() if l.startswith(f'cpu{SIBLING} '))
    return [int(v) for v in line.split()[1:9]]

def timed():
    for k in [*CONTROLS,*EXTRA,*JOBS]:
        t='runs' if k in EXTRA else task(k)
        if k==REF[t]:continue
        for n in sorted([k] if k in EXTRA else wanted(k)):
            yield n,t

def schedule_pairs():
    rng=random.Random(2401)
    items=[(n,t,p) for n,t in timed() for p in PADS]
    for rep,seed in enumerate(SEEDS['reserve']):
        for n,t,p in rng.sample(items,len(items)):
            yield rep,seed,n,t,p,rng.sample([n,REF[t]],2)

def verify_links():
    for n in [*REF.values(),*(n for n,t in timed())]:
        rec=read(pfile(n))
        for p,b in zip(PADS,rec['builds'],strict=True):
            assert sha((OUT/n/binname(p)).read_bytes())==b['sha']

def collect():
    assert all(path(j).exists() for j in JOBS.values())
    os.sched_setaffinity(0,{CPU})
    verify_links()
    for t in TASKS:
        for seed in SEEDS['reserve']:expected(t,'reserve',seed)
    begin=time.monotonic()
    rows=[]
    for rep,seed,n,t,p,order in schedule_pairs():
        if not rows or rows[-1]['rep']!=rep:print(time.strftime('%T'),rep,len(rows),flush=True)
        pre=sibling()
        ns=[]
        for name in order:
            x=run(OUT/name,'./'+binname(p),str(seed))
            assert not x.stderr
            ns.append(check(x,t,'reserve',seed))
        ticks=[b-a for a,b in zip(pre,sibling())]
        rows.append(dict(rep=rep,seed=seed,name=n,task=t,pad=p,order=order,ns=ns,ticks=ticks))
    write(DATA/'pairs.json.gz',dict(cpu=CPU,sibling=SIBLING,rows=rows,seconds=time.monotonic()-begin))

if __name__=='__main__':collect()
