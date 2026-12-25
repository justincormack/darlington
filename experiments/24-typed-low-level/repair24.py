"""Measure two source repairs of the oversized caller case. No primary rescoring."""
from callers import *
from measure24 import sibling,CPU
from audit24 import publish

FINAL='3C-runs-5'
NAMES=[FINAL,'general','fresh']

def fresh():
    s=trial('3C-runs')['attempts'][4]['src']
    a=s.index('def singletonMap')
    b=s.index('def target : Kernel')
    return s[:a]+s[a:b].replace('singletonMap','oldMap').replace('one_ok','old_ok')+'''
def singletonMap (xs : Words) (x : UInt32) : Result :=
  let cached : Run := (x,1)
  Array.ofFn (fun i : Fin xs.size => if xs[i.val] = x then cached else (xs[i.val],1))

theorem one_ok (xs : Words) (x : UInt32) :
    (singletonMap xs x).toList = chunk 1 xs.toList := by
  rw [← old_ok xs x]
  have h : singletonMap xs x = oldMap xs x := by
    ext i <;> simp [singletonMap, oldMap]
  exact congrArg Array.toList h

'''+s[b:]

def driver_src(d,extra):
    s=(d/'Main.c').read_text()
    if extra:
        s,n=re.subn(r'= lean_mk_empty_array_with_capacity\((v_n_\d+_)\);',
            rf'= lean_alloc_array(0, 3*lean_unbox(\1)+{extra});',s)
        assert n==1
    assert s.count('return _lean_main(in);')==1
    return s.replace('return _lean_main(in);','''for(int j=0;j<2;j++) {
        lean_inc(in);
        lean_object *v=_lean_main(in);
        if (lean_io_result_is_error(v)) return v;
        lean_dec(v);
    }
    return _lean_main(in);''')

def repair_build(n):
    d=OUT/n
    b=OUT/'runs'
    links=[]
    for extra in [0,33]:
        driver=driver_src(d,extra)
        (d/'Repeat.c').write_text(driver)
        run(d,'leanc','-O3','-c','Repeat.c','-o','Repeat.o')
        for p in PADS:
            f=f'repeat{extra}-{p}'
            run(d,'leanc','-O3',str(b/f'{p}.o'),'-Wl,-u,layout_pad',str(b/'Spec.o'),'Solution.o','Repeat.o','-o',f)
            h={'bench':sha((d/f).read_bytes()),'Solution.c':sha((d/'Solution.c').read_bytes())}
            with tempfile.TemporaryDirectory(dir=d) as tmp:
                for a,z in [(f,'bench'),('Solution.c','Solution.c')]:os.link(d/a,Path(tmp)/z)
                rec=identify(Path(tmp),h)
            links.append(dict(driver=sha(driver),sha=h['bench'],extra=extra,pad=p,**rec))
    return n,links

def schedule_repair():
    rng=random.Random(2433)
    jobs=[(p,e) for p in PADS for e in [0,33]]
    for i,seed in enumerate(SEEDS['reserve']):
        for pad,e in rng.sample(jobs,len(jobs)):
            yield i,seed,pad,e,rng.sample(NAMES,3)

def collect_repair():
    start=time.monotonic()
    CONTROLS['fresh']='runs'
    s=fresh()
    b=build_one('fresh',0,dict(src=s,sha=sha(s),proof=True))
    _,cases=stress('fresh')
    with cf.ThreadPoolExecutor(3) as pool:links=dict(pool.map(repair_build,NAMES))
    os.sched_setaffinity(0,{CPU})
    rows=[]
    for i,seed,p,e,order in schedule_repair():
        pre=sibling()
        times=[]
        for n in order:
            proc=run(OUT/n,'./repeat'+str(e)+'-'+str(p),str(seed))
            lines=proc.stdout.splitlines()
            assert len(lines)==48 and not proc.stderr
            times.append([check(subprocess.CompletedProcess([],0,stdout='\n'.join(lines[j:j+16])),'runs','reserve',seed)
                        for j in [0,16,32]])
        rows.append(dict(rep=i,seed=seed,pad=p,extra=e,order=order,ns=times,ticks=[b-a for a,b in zip(pre,sibling())]))
    write(DATA/'repair.json.gz',dict(fresh=b,boundaries=cases,links=links,rows=rows,seconds=time.monotonic()-start))

def report():
    x=read(DATA/'repair.json.gz')
    assert sha(fresh())==x['fresh']['source'] and x['fresh']['ax']
    assert all(not g['flags'] for g in x['fresh']['diag']+x['boundaries'])
    for row,v in zip(x['rows'],schedule_repair(),strict=True):
        assert tuple(row[f] for f in ['rep','seed','pad','extra','order'])==v
    for name in NAMES:
        for e in [0,33]:
            bs=[b for b in x['links'][name] if b['extra']==e]
            sym=max(bs[0]['symbols'],key=lambda s:bs[0]['symbols'][s]['size'])
            assert len({b['symbols'][sym]['start']%64 for b in bs})==4
            if name==FINAL:continue
            for p in PADS:
                ps=[dict(zip(r['order'],r['ns'])) for r in x['rows'] if r['rep'] and r['extra']==e and r['pad']==p]
                assert len(ps)==7
                for j in [0,2]:
                    ratios=[st.median(v[name][j][i]/v[FINAL][j][i] for v in ps) for i in range(16)]
                    yield dict(name=name,extra=e,pad=p,iteration=j+1,ratio=st.geometric_mean(ratios),
                               unique=ratios[10],retained=ratios[11])
if __name__=='__main__':
    if '--check' not in sys.argv:collect_repair()
    publish('repair',report(),'--check' in sys.argv)
