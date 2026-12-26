"""Charge complete fresh builds, same-input replay and tool startup separately."""
from cohorts import *
from statistics import median
def full(n,mode,cache):
    log=[]
    old=cli.read(D/'build'/f'{n}base.json.gz')
    case=old['cases'][n+'base'+mode]
    with tempfile.TemporaryDirectory(dir=W) as t:
        d=Path(t)
        s=SRC/f'{n}base.{ext[n[1]]}'
        dest=d/('kernel'+s.suffix)
        shutil.copy(s,dest)
        start=time.perf_counter()
        if mode=='Rust':reference(d,log)
        else:
            if cache:
                p=BUILD/(n+'base'+mode)/'post.bc'
                assert hashfile(dest)==old['source'] and hashfile(p)==case['post']['sha']
                shutil.copyfile(p,d/'post.bc')
            else:
                frontend(d,log,n[1])
                run(d,log,'middle',opt+['-passes='+PIPES[mode[0]],'input.bc','-o','post.bc'])
            run(d,log,'backend',llc+['-O3','-filetype=obj','post.bc','-o','leaf.o'])
        run(d,log,'link',['ld','-shared','-z','defs','-z','noexecstack','-Bsymbolic','--build-id=none','-Ttext','0x2000','leaf.o','-o','0.so'])
        wall=time.perf_counter()-start
        assert hashfile(d/'0.so')==case['links']['0']['sha'],(n,mode)
    return dict(key=n+'base'+mode,cache=int(cache),wall=wall,cpu=sum(x['cpu'] for x in log),rss=max(x['rss'] for x in log),log=log)
def measure():
    starts=[]
    rows=[]
    rng=random.Random(330036)
    for _ in range(3):
        for tool in ['rustc','clang-19',L/'llvm-as',L/'opt',L/'llc','ld']:
            run(W,starts,str(Path(tool).name),[tool,'--version'])
        jobs=[(n,m,False) for n in names for m in ['M3','R3','F3']+(['Rust'] if n[1]=='H' else [])]
        jobs+=[(n,'R3',True) for n in names]
        rng.shuffle(jobs)
        for job in jobs:rows.append(full(*job))
    cli.write(D/'compile.json.gz',dict(launch=starts,rows=rows))
def report():
    q=cli.read(D/'compile.json.gz')
    rows=[]
    for k,c in sorted(set((r['key'],r['cache']) for r in q['rows'])):
        trials=[v for v in q['rows'] if (v['key'],v['cache'])==(k,c)]
        def ms(seq):return round(1000*median(seq),3)
        r=dict(key=k,cached_post=c)
        for step in ['front','middle','backend','rust','link']:
            r[step]=ms(sum(j['wall'] for j in v['log'] if j['stage']==step) for v in trials)
        rows.append(dict(**r,total_ms=ms(v['wall'] for v in trials),cpu_ms=ms(v['cpu'] for v in trials),peak_kib=max(v['rss'] for v in trials)))
    cli.table(D/'compile.csv',rows)
    print({k:ms(v['wall'] for v in q['launch'] if v['stage']==k) for k in sorted(set(v['stage'] for v in q['launch']))})
if __name__=='__main__':
    if 'collect' in sys.argv:measure()
    report()
