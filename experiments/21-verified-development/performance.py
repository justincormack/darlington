"""Measure independently rebuilt passing drafts against the matching control."""
from native import *
from grade import grades
from trace import trace
import concurrent.futures
def targets(k):
    session=readrun(k)
    for i,(g,(_,body)) in enumerate(zip(grades(k),session['drafts'],strict=True)):
        if g['ok']:yield i+1,body
def build(k):
    stage=readrun(k)['stage']
    for i,body in targets(k):
        path=runpath(k)/f'build{i}.json'
        if path.exists():continue
        name=k+'-'+str(i)
        row=compile_one(name,stage,body)
        if stage in ['mask','port']:row['dispatch']=trace(body,stage)
        save(path,row)
        print(name,flush=True)
def sibling():
    return list(map(int,next(s for s in Path('/proc/stat').read_text().splitlines() if s.startswith('cpu12 ')).split()[1:9]))
def measure(ids):
    os.sched_setaffinity(0,{4})
    cases=[]
    for k in ids:
        stage=readrun(k)['stage']
        for i,_ in targets(k):
            name=k+'-'+str(i)
            assert sha((W/'native'/name/'bench').read_bytes())==load(runpath(k)/f'build{i}.json')['files']['bench']
            cases.append((name,stage))
    rng=random.Random(21117)
    for ref in {s for _,s in cases}:
        assert sha((W/'native'/ref/'bench').read_bytes())==load(D/'controls'/(ref+'.json'))['files']['bench']
    rows=[]
    for j in range(8):
        expected={}
        for name,ref in cases:
            if ref not in expected:expected[ref]=oracle(ref,7821+j,512,128)
        for name,ref in rng.sample(cases,len(cases)):
            order=rng.sample([ref,name],2)
            ticks=sibling()
            ns={}
            for key in order:
                chk,ns[key]=run(key,7821+j,512,128)
                assert chk==expected[ref],(key,chk)
            rows.append(dict(id=name,ref=ref,rep=j,order=order,ns=ns,sums=chk,
                             sibling=[b-a for a,b in zip(ticks,sibling())]))
        print('round',j,flush=True)
    gz(D/'times.json.gz',rows)
def ratios():
    times={}
    for x in unpack(D/'times.json.gz'):
        if not x['rep']:continue
        ts=times.setdefault(x['id'],[[] for _ in range(4)])
        for l,v,b in zip(ts,x['ns'][x['id']],x['ns'][x['ref']]):l.append(v/b)
    return {k:[st.median(v) for v in vs] for k,vs in times.items()}
if __name__=='__main__':
    ids=sys.argv[2:] or [j['id'] for w in load(D/'freeze.json')['waves'] for j in w]
    if sys.argv[1]=='build':
        with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(build,ids))
    if sys.argv[1]=='time':measure(ids)
