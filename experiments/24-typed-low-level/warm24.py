"""Post-study diagnostic. Repeat the full caller three times in one process."""
from audit24 import *
from collections import defaultdict

def sample_names():
    return {**{x['nominee']:x['task'] for x in records(DATA/'sessions.csv')},
            **{k:t for k,t in CONTROLS.items() if k!='compact2'},**dict.fromkeys(EXTRA,'runs')}

def equivalent(a,b):
    def norm(xs):
        return {s:dict(x,start=x['start']%64) for s,x in xs.items()}
    return norm(a)==norm(b)

def warm_build(pair):
    n,t=pair
    d=OUT/n
    base=OUT/t
    m=(d/'Main.c').read_text()
    assert m.count('return _lean_main(in);')==1
    s=m.replace('return _lean_main(in);','''for (int j=0;j<2;j++) {
        lean_inc(in);
        lean_object *value=_lean_main(in);
        if (lean_io_result_is_error(value)) return value;
        lean_dec(value);
    }
    return _lean_main(in);''')
    (d/'Warm.c').write_text(s)
    run(d,'leanc','-O3','-c','Warm.c','-o','Warm.o')
    builds=[]
    for p,orig in zip(PADS,read(pfile(n))['builds'],strict=True):
        f='warm'+str(p)
        run(d,'leanc','-O3',str(base/f'{p}.o'),'-Wl,-u,layout_pad',str(base/'Spec.o'),'Solution.o','Warm.o','-o',f)
        hs={'bench':sha((d/f).read_bytes()),'Solution.c':sha((d/'Solution.c').read_bytes())}
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            for a,b in [(f,'bench'),('Solution.c','Solution.c')]:os.link(d/a,Path(tmp)/b)
            w=identify(Path(tmp),hs)
        assert equivalent(w['symbols'],orig['symbols']),n
        builds.append(dict(sha=hs['bench'],symbols=w['symbols']))
    return n,dict(driver=sha(s),builds=builds)

def schedule_warm():
    rng=random.Random(2407)
    tasks=[(n,t,p) for n,t in sample_names().items() if n!=REF[t] for p in PADS]
    for rep,seed in enumerate(SEEDS['reserve']):
        for n,t,p in rng.sample(tasks,len(tasks)):
            yield rep,seed,n,t,p,rng.sample([n,REF[t]],2)

def collect_warm():
    start=time.monotonic()
    with cf.ThreadPoolExecutor(6) as pool:
        links=dict(pool.map(warm_build,sample_names().items()))
    print('Verified linked placement and symbol hashes',len(links),flush=True)
    os.sched_setaffinity(0,{CPU})
    rows=[]
    for rep,seed,n,t,p,order in schedule_warm():
        expected(t,'reserve',seed)
        before=sibling()
        obs=[]
        for key in order:
            output=run(OUT/key,'./warm'+str(p),str(seed))
            assert not output.stderr
            lines=output.stdout.splitlines()
            assert len(lines)==48
            obs.append([check(subprocess.CompletedProcess([],0,stdout='\n'.join(lines[i:i+16])),t,'reserve',seed)
                        for i in [0,16,32]])
        rows.append(dict(name=n,task=t,pad=p,order=order,rep=rep,seed=seed,ns=obs,
                         ticks=[b-a for a,b in zip(before,sibling())]))
    write(DATA/'warm.json.gz',dict(links=links,rows=rows,elapsed=time.monotonic()-start))

def report():
    x=read(DATA/'warm.json.gz')
    for n,bs in x['links'].items():
        for b,orig in zip(bs['builds'],read(pfile(n))['builds'],strict=True):
            assert equivalent(b['symbols'],orig['symbols'])
    groups=defaultdict(list)
    for r,order in zip(x['rows'],schedule_warm(),strict=True):
        assert tuple(r[f] for f in ['rep','seed','name','task','pad','order'])==order
        if not r['rep']:continue
        ns=dict(zip(r['order'],r['ns']))
        for j in range(3):
            a,b=ns[r['name']][j],ns[REF[r['task']]][j]
            groups[r['name'],r['pad'],j].append((a,b))
    for (n,p,j),obs in groups.items():
        v=[st.median(a[i]/b[i] for a,b in obs) for i in range(16)]
        yield dict(name=n,pad=p,iteration=j+1,ratio=st.geometric_mean(v),omitFirst=st.geometric_mean(v[1:]),
                   firstNs=st.median(a[0] for a,b in obs),refNs=st.median(b[0] for a,b in obs),
                   **{f'c{i}':r for i,r in enumerate(v)})
if __name__=='__main__':
    if '--check' not in sys.argv:collect_warm()
    publish('warm',report(),'--check' in sys.argv)
