"""Post-study witness. Change only the capacity requested by the input producer."""
from replay24 import *
from exact import exact

SEED=SEEDS['reserve'][0]

def changed(d,extra):
    # Non-edge inputs only. Match the size argument in Test24.input.
    s=(d/'Driver.c').read_text()
    v,count=re.subn(r'= lean_mk_empty_array_with_capacity\((v_n_\d+_)\);',
        rf'= lean_alloc_array(0, 3*lean_unbox(\1)+{extra});',s)
    assert count==1
    return v

def stress(name):
    d=OUT/name
    rows=[]
    for extra in (32,33):
        src=changed(d,extra)
        (d/'Larger.c').write_text(src)
        run(d,'leanc','-O3','-DRUNS',str(OUT/'runs/Spec.o'),'Solution.o','Larger.c',str(ROOT/'CheckOutput.c'),
            str(ROOT/'Meter.c'),*meter.WRAP,'-o','larger')
        p=run(d,'./larger',str(SEED))
        check(p,'runs','reserve',SEED)
        raw=(d/'exact.bin').read_bytes()
        assert raw==exact('runs',SEED)
        (d/'exact.bin').unlink()
        diag=meter.counters(p.stderr)
        dims=expected('runs','reserve',SEED)[1]
        assert [r['live'] for r in diag]==[l for n,l in dims]
        rows.append(dict(extra=extra,exact=sha(raw),driver=sha(src),probe=sha((d/'larger').read_bytes()),
                         flags=meter.flags('runs',diag,[n for n,l in dims]),rows=diag))
    return name,rows

def general():
    src=trial('3C-runs')['attempts'][4]['src']
    assert 'then singletonMap' in src
    return src[:src.index('def target : Kernel')]+'''@[noinline] def target : Kernel := fun limit xs => regular limit xs

theorem answer : Goal target := regular_ok
'''

def collect():
    start=time.monotonic()
    exact('runs',SEED)
    k='general'
    CONTROLS[k]='runs'
    src=general()
    b=build_one(k,0,dict(src=src,sha=sha(src),proof=True))
    names=[b['id'] for key in JOBS if task(key)=='runs' for b in meta(key)]
    with cf.ThreadPoolExecutor(7) as pool:
        rows=dict(pool.map(stress,[*names,k]))
    write(DATA/'callers.json.gz',dict(seed=SEED,repair=b,rows=rows,seconds=time.monotonic()-start))

def audit():
    v=read(DATA/'callers.json.gz')
    assert v['seed']==SEED and v['repair']['source']==sha(general()) and v['repair']['ax']
    assert set(v['rows'])=={b['id'] for k in JOBS if task(k)=='runs' for b in meta(k)}|{'general'}
    dims=expected('runs','reserve',SEED)[1]
    digest=sha(exact('runs',SEED))
    print(len(v['rows']),'programs')
    for name,rs in v['rows'].items():
        assert [r['extra'] for r in rs]==[32,33]
        for r in rs:
            assert r['exact']==digest
            assert r['flags']==[list(f) for f in meter.flags('runs',r['rows'],[n for n,l in dims])]
            if r['flags']:print(name,r['extra'],r['flags'][:4])

if __name__=='__main__':
    if '--check' not in sys.argv:collect()
    audit()
