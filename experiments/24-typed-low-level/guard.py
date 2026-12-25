"""One external observation. Use the finalist's existing general path on oversized inputs."""
from repair24 import *
from collections import defaultdict

def inject(src):
    s,n=re.subn(' = l_target\\(',' = route(',src)
    assert n==1
    return (ROOT/'Guard.c').read_text()+s

def prepare():
    d=OUT/FINAL
    b=OUT/'runs'
    for f in ['Bounds','Reservation']:
        shutil.copyfile(ROOT/(f+'.lean'),d/(f+'.lean'))
        run(d,'lean','-j1','-o',f+'.olean',f+'.lean')
    shutil.copyfile(ROOT/'Guard.lean',d/'Guard.lean')
    proof=run(d,'lean','-j1','Guard.lean').stdout
    assert 'sorryAx' not in proof
    record=dict(proof=proof,links=[],samples=[])
    for e in (0,32,33):
        diag=(d/'Driver.c').read_text() if not e else changed(d,e)
        diag=inject(diag)
        (d/'Guarded.c').write_text(diag)
        run(d,'leanc','-O3','-DRUNS',str(b/'Spec.o'),'Solution.o','Guarded.c',str(ROOT/'CheckOutput.c'),
            str(ROOT/'Meter.c'),*meter.WRAP,'-o','guardprobe')
        samples=[]
        for seed in RESERVE:
            p=run(d,'./guardprobe',str(seed))
            check(p,'runs','reserve',seed)
            assert (d/'exact.bin').read_bytes()==exact('runs',seed)
            (d/'exact.bin').unlink()
            rows=meter.counters(p.stderr)
            assert not meter.flags('runs',rows,[n for n,v in expected('runs','reserve',seed)[1]])
            samples.append(dict(seed=seed,rows=rows,exact=sha(exact('runs',seed))))
        record['samples'].append(dict(extra=e,driver=sha(diag),binary=sha((d/'guardprobe').read_bytes()),samples=samples))
        if e==32:continue
        src=inject(driver_src(d,e))
        (d/'Guarded.c').write_text(src)
        run(d,'leanc','-O3','-c','Guarded.c','-o','Guarded.o')
        for pad in PADS:
            f=f'guard{e}-{pad}'
            run(d,'leanc','-O3',str(b/f'{pad}.o'),'-Wl,-u,layout_pad',str(b/'Spec.o'),'Solution.o','Guarded.o','-o',f)
            h={'bench':sha((d/f).read_bytes()),'Solution.c':sha((d/'Solution.c').read_bytes())}
            with tempfile.TemporaryDirectory(dir=d) as tmp:
                for a,z in [(f,'bench'),('Solution.c','Solution.c')]:os.link(d/a,Path(tmp)/z)
                rec=identify(Path(tmp),h)
            record['links'].append(dict(driver=sha(src),sha=h['bench'],extra=e,pad=pad,**rec))
    return record

def collect_guard():
    start=time.monotonic()
    x=prepare()
    os.sched_setaffinity(0,{CPU})
    rows=[]
    names=[FINAL,'guard','general']
    rng=random.Random(2427)
    for i,seed,p,e,_ in schedule_repair():
        order=rng.sample(names,len(names))
        pre=sibling()
        times=[]
        for n in order:
            folder=OUT/(FINAL if n=='guard' else n)
            proc=run(folder,'./'+('guard' if n=='guard' else 'repeat')+str(e)+'-'+str(p),str(seed))
            lines=proc.stdout.splitlines()
            assert len(lines)==48 and not proc.stderr
            times.append([check(subprocess.CompletedProcess([],0,stdout='\n'.join(lines[j:j+16])),'runs','reserve',seed)
                        for j in [0,16,32]])
        rows.append(dict(rep=i,seed=seed,pad=p,extra=e,order=order,ns=times,ticks=[b-a for a,b in zip(pre,sibling())]))
    write(DATA/'guard.json.gz',dict(**x,rows=rows,seconds=time.monotonic()-start))

def checks():
    x=read(DATA/'guard.json.gz')
    from warm24 import equivalent
    bs=read(DATA/'repair.json.gz')['links'][FINAL]
    for a,b in zip(x['links'],bs,strict=True):
        assert equivalent(a['symbols'],b['symbols'])
    assert [r['extra'] for r in x['samples']]==[0,32,33]
    for g in x['samples']:
        for v,seed in zip(g['samples'],RESERVE,strict=True):
            assert seed==v['seed'] and v['exact']==sha(exact('runs',seed))
            assert not meter.flags('runs',v['rows'],[n for n,l in expected('runs','reserve',seed)[1]])
    print(x['proof'])
    for e in (0,33):
        for pad in PADS:
            sub=[dict(zip(r['order'],r['ns'])) for r in x['rows'] if r['rep'] and r['extra']==e and r['pad']==pad]
            assert len(sub)==7
            for j in (0,2):
                for ref in (FINAL,'general'):
                    v=[st.median(r['guard'][j][c]/r[ref][j][c] for r in sub) for c in range(16)]
                    yield dict(extra=e,pad=pad,iteration=j+1,ref=ref,ratio=st.geometric_mean(v),unique=v[10],retained=v[11])
if __name__=='__main__':
    if '--check' not in sys.argv:collect_guard()
    publish('guard',checks(),'--check' in sys.argv)
