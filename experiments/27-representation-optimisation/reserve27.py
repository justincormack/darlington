"""Evaluate frozen nominations, controls and counterfactuals, with no re-selection."""
from replay27 import *
from hidden27 import extra
SEEDS=range(301,304)
ROUNDS=9
PADS=(0,32)

def reference(t,a):return t+'-'+(a if a in 'HM' else 'A')
def resolve(k,i):
    if i is None:return None
    if i==-1:return reference(*k.split('-')[0:1],k.split('-')[1][0])
    return f'{k}.{i}'
def roster(nominations):
    for t,a in itertools.product(('compact','bitmap'),'HMA'):
        yield reference(t,a),(t,a,'L',1,4),None
    for k,n in nominations.items():
        r=result(k)
        for i in sorted({i for i in n['picks'].values() if i!=None and i>=0}):
            yield resolve(k,i),r['job'],r['attempts'][i]

def prepare(item):
    id,job,attempt=item
    t,arm,v,b,cpu=job
    d=WORK/'bench'/id
    d.mkdir(exist_ok=True,parents=True)
    f=packet(d,*job)
    if attempt:f.write_text(attempt['src'])
    rec={'task':t,'repair':v=='R','source':sha(f.read_bytes()),'placements':{}}
    rec.update(build(d,arm))
    if attempt:assert rec['obj']==attempt['obj'] and rec['bin']==attempt['bin']
    try:
        rec['hidden']=extra(d,t,v=='R')
        for pad in PADS:
            sub=d/str(pad)
            sub.mkdir(exist_ok=True)
            link(d,pad)
            g=fingerprint(d)
            if pad and g['entry']==rec['placements'][0]['entry']:
                link(d,64)
                g=fingerprint(d)
                g['override']=64
            rec['placements'][pad]=g
            for seed in SEEDS:validate(d,seed)
            shutil.copy(d/'program',sub/'program')
        assert rec['placements'][0]['entry']!=rec['placements'][32]['entry']
    except (ValueError,subprocess.TimeoutExpired) as e:
        rec['failure']=str(e)
    return id,rec

def reserve():
    start=time.time()
    rosterlist=list(roster(read(DATA/'nominations.json')))
    with cf.ThreadPoolExecutor(4) as p:
        records=dict(p.map(prepare,rosterlist))
    print('Prepared',len(records),'in',time.time()-start,flush=True)
    os.sched_setaffinity(0,{4})
    rng=random.Random(272727)
    jobs=[(i,pad) for i,r in records.items() for pad in PADS if 'failure' not in r and not r['repair']]
    order=[]
    bench=time.time()
    for seed in SEEDS:
        rng.shuffle(jobs)
        for id,pad in jobs:
            rec=records[id]
            g=rec['placements'][pad]
            d=WORK/'bench'/id/str(pad)
            assert sha((d/'program').read_bytes())==g['bin']
            order.append([id,pad,seed])
            before=sibling(4)
            then=time.monotonic()
            try:
                rows=sample(d,seed,ROUNDS)
                assert len(rows)==ROUNDS*4
            except (ValueError,subprocess.TimeoutExpired) as e:
                rec['failure']=str(e)
                continue
            g.setdefault('samples',[]).append(dict(seed=seed,rows=rows,wall=time.monotonic()-then,sibling=sibling(4)-before))
    write(DATA/'reserve.json.gz',dict(start=start,bench=bench,wall=time.time()-start,order=order,records=records))
if __name__=='__main__':reserve()
