"""Cross-check both controls on the changed task using unchanged compiled helpers."""
from tasks24 import *

def test(k,t):
    d=WORK/k
    main=(d/'Main.c').read_text()
    (d/'Driver.c').write_text(meter.driver(main,t))
    run(d,'leanc','-O3','Spec.c','Solution.c','Driver.c',str(ROOT/'Meter.c'),*meter.WRAP,'-o','wide')
    old,_=instrument((d/'Solution.c').read_text(),main,t)
    # The direct probe prints only the old direct indexed write count.
    old=old.replace('static size_t writes, shared, copied','static size_t writes, shared; size_t copied').replace('copied, ctors','copied; static size_t ctors')
    narrow=re.sub(r'(\w+) = l_target\([^;]*;',lambda m:'copied=0;\n'+m[0]+'\ndprintf(2,"%zu\\n",copied);',main)
    (d/'Old.c').write_text(old)
    (d/'Caller.c').write_text('extern int dprintf(int,const char*,...); extern __SIZE_TYPE__ copied;\n'+narrow)
    run(d,'leanc','-O3','Spec.c','Old.c','Caller.c','-o','narrow')
    rows=[]
    for seed in (0,SEEDS['train'][0]):
        p=run(d,'./wide',str(seed))
        q=run(d,'./narrow',str(seed))
        for v in (p,q):check(v,t,'train',seed)
        diag=meter.counters(p.stderr)
        for (c,z,n),(_,live),x,o in zip(cases('train',seed),expected(t,'train',seed)[1],diag,q.stderr.splitlines(),strict=True):
            assert x['live']==live and not x['mismatch']
            rows.append(dict(seed=seed,c=c,z=z,n=n,old=int(o),**x))
    return dict(files=files(d),rows=rows)

if __name__=='__main__':
    if '--check' not in sys.argv:
        write(DATA/'boundary.json.gz',{t+v:test(t+v,t) for t in TASKS for v in '0123'})
    for k,d in read(DATA/'boundary.json.gz').items():
        t=k[:-1]
        rows=d['rows']
        flags=meter.flags(t,rows,[r['n'] for r in rows])
        assert bool(flags)==(k in ('runs1','runs2','compact2'))
        print(k,len(rows),len(flags),max(x['old'] for x in rows),max(x['copied'] for x in rows))
