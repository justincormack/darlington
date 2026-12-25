"""Fresh timings of unique reserved workers from 22. Reuse verified binaries by digest."""
from native import *
import sys,re

SEEDS=[876510+973*i for i in range(6)]

def selected():
    seen=set()
    for r in records(DATA/'split.csv'):
        if r['group']!='validation' or not r['worker'] or r['worker'] in seen:continue
        seen.add(r['worker'])
        yield r['id']

def sums():
    src=(PREV/'oracle.py').read_text().replace('251+','381+').replace('32765+','40957+')
    ns={}
    exec(src,ns)
    return {seed:ns['expected']('compact',seed) for seed in SEEDS}

def readout(p,expect):
    out=sorted(tuple(map(int,x.split())) for x in p.stdout.splitlines())
    assert [(i,z) for i,z,t in out]==list(enumerate(expect))
    return [t for i,z,t in out]

def probe(k,expected):
    base=OLD/k
    d=WORK/'validation'/k
    d.mkdir(exist_ok=True,parents=True)
    src=(base/'Solution.c').read_text()
    driver=(base/'Main.c').read_text()
    s,m=instrument(src,driver,'compact')
    (d/'s.c').write_text(s)
    (d/'m.c').write_text(m)
    run(d,'leanc','-O3',str(OLD/'inputs/compact/Spec.o'),'s.c','m.c','-o','probe')
    p=run(d,'./probe',str(SEEDS[0]))
    readout(p,expected)
    values=counters(p.stderr)
    assert len(values)==800
    groups=[]
    for i in range(10):
        data=values[i*4:i*4+4] if i<8 else values[32:416] if i==8 else values[416:]
        groups.append({f:sum(v[f] for v in data) for f in values[0]})
    return k,dict(counters=groups,probe=sha((d/'probe').read_bytes()))

CONTROL=['2Acompact-6','2Acompact-7','2Bcompact-9']
def test():
    start=time.monotonic()
    expect=sums()
    keys=list(selected())+CONTROL
    hashes={}
    for k in keys+['compact-1']:
        sid,i=k.split('-')
        rec=read(PREV/'data/replay'/(sid+'.json'))[i]
        assert sha((OLD/k/'bench').read_bytes())==rec['linked']['bench']
        assert sha((OLD/k/'Solution.c').read_bytes())==rec['c']
        assert sha((OLD/k/'Main.c').read_bytes())==rec['driver']
        hashes[k]=rec['linked']['bench']
    with cf.ThreadPoolExecutor(6) as p:
        probes=dict(p.map(lambda k:probe(k,expect[SEEDS[0]]),keys))
    print('probes',len(probes),flush=True)
    os.sched_setaffinity(0,{4})
    rng=random.Random(2397)
    rows=[]
    for seed in SEEDS:
        for k in rng.sample(keys,len(keys)):
            row={x:readout(run(OLD/x,'./bench',str(seed)),expect[seed]) for x in rng.sample([k,'compact-1'],2)}
            rows.append(dict(k=k,seed=seed,ns=row,order=list(row)))
        print(time.strftime('%T'),seed,flush=True)
    write(DATA/'validation.json.gz',dict(probes=probes,hashes=hashes,rows=rows,elapsed=time.monotonic()-start))

def summarise():
    x=read(DATA/'validation.json.gz')
    scores={}
    for k in x['probes']:
        rows=[r['ns'] for r in x['rows'] if r['k']==k and r['seed']!=SEEDS[0]]
        assert len(rows)==5
        scores[k]=[st.median(r[k][i]/r['compact-1'][i] for r in rows) for i in range(10)]
    for k in CONTROL:
        print(k,[round(v,2) for v in scores[k][:8]],x['probes'][k]['counters'][0])
    out=[]
    for i in range(8):
        for f,limit in [('copied',4*40960),('ctors',32),('writes',2*40960),('grows',12)]:
            if (f=='writes' and i>1) or (f=='grows' and i<6):continue
            for ref,base in [('plain',1),('fused',scores[CONTROL[-1]][i])]:
                obs=[(x['probes'][k]['counters'][i][f]>limit,scores[k][i]>1.05*base) for k in selected()]
                out.append(dict(c=i,rule=f,ref=ref,total=len(obs),slow=sum(b for a,b in obs),
                                flagged=sum(a for a,b in obs),hit=sum(a and b for a,b in obs)))
    return out

if __name__=='__main__':
    if '--check' not in sys.argv:test()
    rows=summarise()
    if '--check' in sys.argv:assert [dict(zip(r,map(str,r.values()))) for r in rows]==records(DATA/'validation.csv')
    else:table(DATA/'validation.csv',rows)
