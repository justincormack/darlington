"""Post-study matched diagnostic on run encoding. No selection uses these observations."""
import replay
from measure23 import *
from records23 import records

FRESH=[941912+i*197 for i in range(8)]

def sources():
    for r in records(DATA/'sessions.csv'):
        if r['arm']!='B' or r['task']!='runs':continue
        i=int(r['candidate'].split('-')[-1])
        a=trial(r['key'])['attempts'][i-1]
        fixed=a['src'].replace('Array.emptyWithCapacity (reserve xs)','Array.emptyWithCapacity 64')
        assert fixed!=a['src'] and '(reserve xs)' not in fixed
        yield r['key'],a,fixed

def build_pair(x):
    k,a,fixed=x
    out=[]
    for i,s in enumerate([a['src'],fixed],1):
        r=build_one(k,i,dict(src=s,sha=sha(s),proof=True))
        name,v=place(r)
        assert v['complete']
        out.append(dict(replay=r,links=v))
    return k,out

def collect_matched():
    start=time.monotonic()
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        replay.OUT=Path(tmp)
        setup('runs')
        with cf.ThreadPoolExecutor(3) as pool:meta=dict(pool.map(build_pair,sources()))
        os.sched_setaffinity(0,{CPU})
        rng=random.Random(23044)
        jobs=[(k,p) for k in meta for p in PADS]
        rows=[]
        for rep,seed in enumerate(FRESH):
            expect=[0]*8
            for c,z,n in lengths('reserve',seed):
                expect[c]=(expect[c]*1009+oracle('runs',c,z,n,False))&MAX
            for k,pad in rng.sample(jobs,len(jobs)):
                order=rng.sample([1,2],2)
                pre=sibling()
                ns=[check_output(run(replay.OUT/label(k,i),'./'+binname(pad),str(seed)),expect) for i in order]
                rows.append(dict(key=k,pad=pad,rep=rep,order=order,ns=ns,
                                 ticks=[b-a for a,b in zip(pre,sibling())]))
        write(DATA/'ablation.json.gz',dict(seeds=FRESH,jobs=meta,rows=rows,elapsed=time.monotonic()-start))

def summarise_matched():
    data=read(DATA/'ablation.json.gz')
    assert data['seeds']==FRESH
    assert len(data['rows'])==3*len(PADS)*len(FRESH)
    for r in data['rows']:
        assert sorted(r['order'])==[1,2] and len(r['ns'])==2
        assert all(len(ns)==8 and min(ns)>0 for ns in r['ns'])
    for k,a,fixed in sources():
        builds=data['jobs'][k]
        for j,src in enumerate([a['src'],fixed]):
            b=builds[j]
            assert b['replay']['source']==sha(src) and b['replay']['ax'] and b['links']['complete']
        for p in PADS:
            rows=[r for r in data['rows'] if r['key']==k and r['pad']==p and r['rep']>0]
            assert sorted(r['rep'] for r in rows)==list(range(1,len(FRESH)))
            ratios=[]
            for r in rows:
                ns=dict(zip(r['order'],r['ns']))
                ratios.append([a/b for a,b in zip(ns[1],ns[2])])
            scores=[st.median(col) for col in zip(*ratios)]
            yield dict(key=k,pad=p,adaptiveOverFixed=st.geometric_mean(scores),
                       **{f'c{i}':x for i,x in enumerate(scores)})

if __name__=='__main__':
    if '--check' not in sys.argv:collect_matched()
    publish('ablation',summarise_matched(),'--check' in sys.argv)
