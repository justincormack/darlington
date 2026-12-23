"""Paired shuffled full streams. Kernel times are measured inside the service."""
from matrix import WORK, DATA, bench, packets, expected, sha, sys, grid
import csv
from statistics import mean, median
from collections import defaultdict
from functools import cache
import random
import os
import time
from pathlib import Path

KEY='caller width stride mode queries left split'
SCOPES=bench.SCOPES
jobs={
    'split': [('early',4095,s,m,0,0,delivery) for s,m,delivery in [
        (1,'distinct','even'),(16,'distinct','even'),(1,'mixed','even'),
        (1,'distinct','early'),(1,'distinct','late')]],
    'sum': [('early',w,s,'scan',8,left,'even') for w,s,left in
            [(769,19,1),(2305,4,0),(4095,1,0)]],
}
groups={
    'split': {p:['base','visit','split'] for p in ['1','3','release']},
    'sum': {p:['base','scalar','lanes','pairs'] for p in ['1','3','release','novec']}
}
groups['sum']['both']=['base','lanes','pairs']


jobs['scan']=[('early',w,s,'scan',0,0,'even') for w,s in
              [(4095,1),(769,1),(4095,4),(4095,16),(127,255),(4095,0)]]
jobs['scan'].append(('early',4095,0,'vary',0,0,'even'))
jobs['size']=jobs['sum']
groups['scan']={p:['base','dense'] for p in ['1','3','s','release','novec']}
groups['size']={p:['base','share'] for p in ['3','s','release']}
jobs['edit']=[jobs['sum'][1],jobs['split'][0],jobs['split'][2],jobs['scan'][0],jobs['scan'][-1]]
groups['edit']={p:[v+suffix for suffix in ['','Edit'] for v in
                ['base','lanes','share','split','equal','dense','joined']] for p in ['3','release']}
jobs['repeat']=jobs['edit']
groups['repeat']=groups['edit']
jobs['fresh']=[(caller,w,s,mode,q,left,'even')
               for w,s,q,left in [(897,1,3,0),(3329,7,5,1),(6655,2,2,0)]
               for caller in ['early','required','audit']
               for mode in ['scan','distinct','mixed']]
groups['fresh']={p:['base','lanes','split','equal','dense','joined'] for p in ['3','release']}
jobs['bounds']=jobs['split']
groups['bounds']={p:['equal','checked','assume'] for p in ['1','3','release']}
jobs['equal']=jobs['split']
groups['equal']={p:['split','equal'] for p in ['1','3','release']}

def names(stage):
    return [v+'-'+p for p,vs in groups[stage].items() for v in vs]


@cache
def wire(k):
    caller,w,s,mode,q,left,split=k
    if mode=='vary':
        raw=[bytes([x]) for x in [0,1,4,1,255,2]]
        return ''.join(b.hex()+'\n' for b in raw).encode(),bench.verify.trace(w,raw,q,left,caller=='audit')[2]
    return packets(w,s,mode,split),expected(k)


def sample(stage):
    assert os.sched_getaffinity(0)=={grid.CPU}
    manifest={}
    for f in DATA.glob('*-build.csv'):
        with f.open() as handle:
            for r in csv.DictReader(handle):
                manifest[r['label']]=r['binary']
    labels=names(stage)
    for label in labels:
        assert sha(WORK/label/'grid')==manifest[label],label
    cases=jobs[stage].copy()
    for k in cases:
        wire(k)
    rows=[]
    rng=random.Random(1010)
    # Avoid timing batches during sustained host I/O or CPU contention.
    def pressure():
        return [float(Path('/proc/pressure',field).read_text().split()[1].split('=')[1])
                for field in ['cpu','io']]
    if stage in ['edit','fresh','fresh-layout','ordinary-layout']:
        # CPU 12 is CPU 4's SMT sibling on the recorded host. Pressure
        # alone missed a busy sibling on the first edit study.
        sibling=Path(f'/sys/devices/system/cpu/cpu{grid.CPU}/topology/thread_siblings_list')
        cores=['cpu']
        if sibling.read_text().strip()=='4,12':
            cores.append('cpu12')
        for attempt in range(10 if stage.endswith('-layout') else 60):
            first=bench.cpu()
            time.sleep(2)
            last=bench.cpu()
            def idle(c):
                ticks=[b-a for a,b in zip(first[c],last[c])]
                return ticks[3]/sum(ticks)
            if max(pressure())<20 and all(idle(c)>.7 for c in cores):
                break
        initial=pressure()
    before=bench.cpu()
    for r in range(14):
        rng.shuffle(cases)
        for k in cases:
            caller,w,s,mode,q,left,split=k
            reps=12 if w<1500 else 4
            payload,digest=wire(k)
            rng.shuffle(labels)
            for label in labels:
                bench.RUST=WORK/label/'grid'
                result=bench.rust('borrowed','direct',caller,w,q,left,payload,reps)
                assert result[-1]==digest*reps & bench.verify.MAX
                rows.append([*k,label,r,reps,*result])
    ticks=[]
    for core,after in bench.cpu().items():
        d=[a-b for a,b in zip(after,before[core])]
        ticks.append([core,sum(d),d[3]])
    if stage in ['edit','fresh','fresh-layout','ordinary-layout']:
        bench.run.save(stage+'-pressure','point cpu10 io10',[['before',*initial],['after',*pressure()]])
    bench.run.save(stage+'-cpu','core ticks idle',ticks)
    bench.run.save(stage,KEY+' label round reps '+' '.join(SCOPES)+' digest',rows)


def analyse(stage):
    data=defaultdict(list)
    with (DATA/(stage+'.csv')).open() as f:
        for row in csv.DictReader(f):
            k=tuple(int(row[x]) if x in ['width','stride','queries','left'] else row[x]
                    for x in KEY.split())
            label=row['label']
            assert k in jobs[stage] and label in names(stage)
            reps=int(row['reps'])
            assert int(row['digest'])==wire(k)[1]*reps & bench.verify.MAX
            assert int(row['total'])>=sum(int(row[x]) for x in SCOPES[1:])
            for field in SCOPES:
                values=data[k,label,field]
                assert len(values)==int(row['round'])
                values.append(int(row[field])/reps)
    def summary(keys,label,ref):
        def times(name,scope):
            return [mean(xs) for xs in zip(*(data[k,name,scope][5:] for k in keys),strict=True)]
        def ratios(scope):
            return [round(r,4) for r in bench.run.ratio(times(label,scope),times(ref,scope))]
        return [label,ref,*[round(mean(median(data[k,label,x][5:]) for k in keys),1) for x in SCOPES],
                *ratios('total'),*ratios('update'),*ratios('query')]
    mixes,cells=[],[]
    for profile,vs in groups[stage].items():
        for v in vs:
            label,ref=[n+'-'+profile for n in (v,vs[0])]
            for k in jobs[stage]:
                cells.append([*k,*summary([k],label,ref)])
            for mode in ['all',*sorted({k[3] for k in jobs[stage]})]:
                keys=[k for k in jobs[stage] if mode in ['all',k[3]]]
                mixes.append([mode,*summary(keys,label,ref)])
                if mode=='all':
                    x=mixes[-1]
                    print(label,x[3],x[5],x[7],*x[10:13])
    header=' label ref '+' '.join(SCOPES)+' total_ratio lo hi update_ratio ulo uhi query_ratio qlo qhi'
    bench.run.save(stage+'-mix','mode'+header,mixes)
    bench.run.save(stage+'-cells',KEY+header,cells)


if __name__=='__main__':
    stage=sys.argv[1]
    if '--analyse' not in sys.argv:
        sample(stage)
    analyse(stage)
