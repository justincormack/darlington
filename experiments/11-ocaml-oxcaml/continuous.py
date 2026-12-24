"""Repeat the two diagnostics with a fresh process per batch size and no drains."""
from pressure import BASE,CASES,N
from measure11 import fixture,start,issue,bench
from tools11 import CPU,save,read
import os
import random
import sys


def measure():
    os.sched_setaffinity(0,{CPU})
    rng=random.Random(1116)
    before=bench.cpu()
    rows=[]
    for k in CASES:
        for n in (16,N):
            names=[s+'-pair' for s in BASE]
            clients={s:start(s,k) for s in names}
            expected=fixture(k)[1]*n & bench.verify.MAX
            for r in range(14):
                rng.shuffle(names)
                for s in names:
                    p,binary=clients[s]
                    ns,h=issue(p,n)
                    assert h==expected
                    rows.append([k[1],s,binary,r,n,ns,h])
            for p,_ in clients.values():
                p.stdin.close()
                assert p.wait()==0
    save('continuous-cpu','core ticks idle',[(k,sum(v)-sum(before[k]),v[3]-before[k][3]) for k,v in bench.cpu().items()])
    save('continuous','width source binary round reps ns digest',rows)


def analyse():
    data=read('continuous')
    out=[]
    for k in CASES:
        for n in (16,N):
            series=[]
            for base in BASE:
                v=[r for r in data if int(r['width'])==k[1] and r['source']==base+'-pair' and int(r['reps'])==n]
                assert len(v)==14 and all(int(r['digest'])==fixture(k)[1]*n & bench.verify.MAX for r in v)
                series.append([int(r['ns'])/n for r in v[5:]])
            out.append([k[1],n,*[round(q,4) for q in bench.run.ratio(series[1],series[0])]])
    save('continuous-summary','width reps ratio lo hi',out)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        measure()
    analyse()
