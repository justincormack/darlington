"""Offline order controls on C's realised pool with common, front-loaded setup."""
import random
import re
import statistics as st
import sys
from collections import defaultdict
from choices import put
from inspect_study import ids,read,attempts
from results import performance
from reserve import metadata,STEPS

DRAWS=256


def systematic(pair):
    # A reproducible enumeration independent of training and reserve scores.
    n,a=pair
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)',a['name'].lower())],n


def simulate(k,order,setup,builds,scores):
    t=setup
    deadlines=iter(STEPS)
    checkpoint=next(deadlines,None)
    seen=set()
    best=None
    values={}
    for i,a in order:
        t+=a['end']-a['start']
        while checkpoint is not None and t>checkpoint+1e-6:
            values[str(checkpoint)]=best
            checkpoint=next(deadlines,None)
        if best is None or a['score']<best['train']:
            best=dict(i=i,train=a['score'],ratio=scores.get(f'{k}-{i}',{}).get('first'))
        w=builds[str(i)]['linked']['worker']
        if w not in seen:
            seen.add(w)
            if len(seen) in (5,20,50):values['n'+str(len(seen))]=best
    while checkpoint is not None:
        values[str(checkpoint)]=best
        checkpoint=next(deadlines,None)
    return values


def control():
    scores,_=performance()
    for k in ids():
        if k[1]!='C':continue
        r=read(k)
        pool=attempts(r)
        if not pool:continue
        builds=metadata(k)
        setup=pool[-1][1]['end']-sum(a['end']-a['start'] for _,a in pool)
        rng=random.Random('order22-'+k)
        for method in ['observed','systematic','random']:
            orders={'observed':[pool],'systematic':[sorted(pool,key=systematic)]}.get(method)
            if orders is None:
                orders=[rng.sample(pool,len(pool)) for _ in range(DRAWS)]
            values=defaultdict(list)
            for seq in orders:
                for stamp,pick in simulate(k,seq,setup,builds,scores).items():
                    values[stamp].append(pick)
            for stamp,draws in values.items():
                picked=[d for d in draws if d]
                ratios=[d['ratio'] for d in picked if d['ratio'] is not None]
                yield dict(id=k,method=method,pool=len(pool),setup=setup,point=stamp,
                           draws=len(draws),selected=len(picked),measured=len(ratios),
                           middle=st.median(ratios) if ratios else None,
                           min=min(ratios,default=None),max=max(ratios,default=None))


if __name__=='__main__':put('orders',list(control()),'--check' in sys.argv)
