"""One process per source and case, interleaved paired rounds within each case."""
from tools11 import HERE, DATA, WORK, CPU, sha, read, save
import os
import random
import subprocess as sp
import sys
from functools import cache
from statistics import median, mean
from pathlib import Path

sys.path.insert(0,str(HERE.parent/'09-rust-evolution'))
from study import expected, packets, bench

KEY='caller width stride mode queries left split'
DEV=[('early',4095,s,mode,q,0,'even') for s,mode,q in
     [(1,'scan',0),(4,'scan',0),(1,'distinct',0),(16,'distinct',0),(1,'mixed',0)]]
DEV += [('early',2305,4,'scan',8,0,'even')]
SOURCES={'service':[a+'-'+t+'-'+k for a in 'AB' for t in ['boxed','packed']
                    for k in ['material','pair']]}
CASES={'service':DEV}


@cache
def fixture(k):
    caller,w,s,mode,q,left,split=k
    wire=packets(w,s,mode,split).decode().split()
    return str(w)+' '+' '.join(wire)+'\n',expected(k)


def issue(proc,n):
    proc.stdin.write(str(n)+'\n')
    proc.stdin.flush()
    return list(map(int,proc.stdout.readline().split()))


def start(name,k):
    arm,store,kind=name.split('-')
    exe=WORK/f'{arm}-{store}-normal'/'grid'
    caller,w,s,mode,q,left,split=k
    args=[exe,'bench',kind,caller,str(q),str(left),'direct']
    p=sp.Popen(args,stdin=sp.PIPE,stdout=sp.PIPE,text=True)
    payload,digest=fixture(k)
    p.stdin.write(payload)
    assert issue(p,3)[-1]==3*digest & bench.verify.MAX
    return p,sha(exe)


def sample(stage):
    os.sched_setaffinity(0,{CPU})
    rng=random.Random(1101)
    cases=CASES[stage].copy()
    rng.shuffle(cases)
    rows,alloc=[],[]
    before=bench.cpu()
    for k in cases:
        wire,digest=fixture(k)
        names=SOURCES[stage].copy()
        rng.shuffle(names)
        clients={v:start(v,k) for v in names}
        for r in range(14):
            rng.shuffle(names)
            for name in names:
                p,binary=clients[name]
                for n in (1,16):
                    ns,h=issue(p,n)
                    assert h==n*digest & bench.verify.MAX and ns>0
                    rows.append([*k,name,r,n,ns,h])
        for name,(p,binary) in clients.items():
            n=64
            blank=issue(p,-n)
            a=list(map(int,p.stdout.readline().split()))
            assert a[-1]==n*digest & bench.verify.MAX and blank[-1]==0
            words=lambda x:x[0]+x[2]-x[1]
            alloc.append([*k,name,binary,n,*a,words(blank),(words(a)-words(blank))/n])
            p.stdin.close()
            assert p.wait()==0
    ticks=[]
    for core,end in bench.cpu().items():
        d=[x-y for x,y in zip(end,before[core])]
        ticks.append([core,sum(d),d[3]])
    save(stage+'-cpu','core ticks idle',ticks)
    save(stage+'-gc',KEY+' source sha reps minor promoted major minor_gc major_gc peak_heap_words drain_ns digest blank_words words_per_stream',alloc)
    save(stage,KEY+' source round reps ns digest',rows)


def key(row):
    return tuple(int(row[x]) if x in ['width','stride','queries','left'] else row[x]
                 for x in KEY.split())


def analyse(stage):
    cases=CASES[stage]
    names=SOURCES[stage]
    alloc={}
    for row in read(stage+'-gc'):
        k=key(row)
        n=int(row['reps'])
        assert int(row['digest'])==n*fixture(k)[1] & bench.verify.MAX
        words=sum(int(row[x]) for x in ('major','minor'))-int(row['promoted'])-int(row['blank_words'])
        assert words/n==float(row['words_per_stream'])
        alloc[k,row['source']]=words/n
    times={}
    for r in read(stage):
        k=key(r)
        n=int(r['reps'])
        assert int(r['digest'])==fixture(k)[1]*n & bench.verify.MAX
        t=times.setdefault((k,r['source'],n),[])
        assert int(r['round'])==len(t)
        t.append(int(r['ns'])/n)
    assert len(times)==2*len(cases)*len(names)==2*len(alloc)
    rows=[]
    for k in cases:
        for v in names:
            values=[times[k,v,n] for n in (1,16)]
            assert all(len(t)==14 for t in values)
            rows.append([*k,v,alloc[k,v],*[round(median(t[5:]),1) for t in values]])
    save(stage+'-cases',KEY+' source words single_ns sustained_ns',rows)
    summary=[]
    for v in names:
        for n in [1,16]:
            def rounds(label):
                return [mean(times[k,label,n][r] for k in cases) for r in range(5,14)]
            ref=next((u for u in names if u.split("-")[0]==v.split("-")[0].replace("C","B") and u.endswith('packed-pair')),names[0])
            ratios=bench.run.ratio(rounds(v),rounds(ref))
            summary.append([v,n,round(mean(median(times[k,v,n][5:]) for k in cases),1),
                            ref,*[round(x,4) for x in ratios]])
            print(*summary[-1])
    save(stage+'-mix','source reps mean_ns reference ratio lo hi',summary)


if __name__=='__main__':
    stage=sys.argv[1]
    if '--analyse' not in sys.argv:
        sample(stage)
    analyse(stage)
