"""Diagnostic on the two surprising Required losses after scoring."""
from tools11 import CPU,save,read
from measure11 import fixture,start,issue,bench
from placement import layout
from statistics import median
import os
import random
import sys

BASE=['B3-packed','B3-reuse']
CASES=[('required',1009,13,'scan',2,1,'even'),('required',3072,1,'scan',4,0,'even')]
N=256


def measure():
    layout(BASE,'pressure')
    os.sched_setaffinity(0,{CPU})
    before=bench.cpu()
    rng=random.Random(1115)
    rows=[]
    for k in CASES:
        names=[s+pad+'-pair' for s in BASE for pad in ('','p','pp')]
        clients={s:start(s,k) for s in names}
        expected=fixture(k)[1]*N & bench.verify.MAX
        for r in range(14):
            rng.shuffle(names)
            for s in names:
                p,binary=clients[s]
                ns,h=issue(p,N)
                assert h==expected
                assert issue(p,-N)[-1]==0
                alloc=list(map(int,p.stdout.readline().split()))
                assert alloc[-1]==expected
                rows.append([k[1],s,binary,r,N,ns,*alloc])
        for p,_ in clients.values():
            p.stdin.close()
            assert p.wait()==0
    save('pressure-cpu','core ticks idle',[(k,sum(v)-sum(before[k]),v[3]-before[k][3]) for k,v in bench.cpu().items()])
    save('pressure','width source binary round reps ns minor promoted major minor_gc major_gc peak_heap_words drain_ns digest',rows)


def analyse():
    data=read('pressure')
    out=[]
    for k in CASES:
        for pad in ('','p','pp'):
            series=[]
            for base in BASE:
                v=[r for r in data if r['width']==str(k[1]) and r['source']==base+pad+'-pair']
                assert len(v)==14 and all(int(r['digest'])==fixture(k)[1]*N & bench.verify.MAX for r in v)
                series.append([int(r['ns'])/N for r in v[5:]])
            out.append([k[1],len(pad),*[round(median(t)) for t in series],
                        *[round(q,4) for q in bench.run.ratio(series[1],series[0])]])
    save('pressure-summary','width placement fresh_ns reuse_ns ratio lo hi',out)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        measure()
    analyse()
