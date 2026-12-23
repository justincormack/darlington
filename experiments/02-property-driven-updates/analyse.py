"""Reproduce the timing tables and held-out predictions from raw paired rounds."""
import csv
from pathlib import Path
from statistics import median
import numpy as np

DATA = Path(__file__).parent/'data'


def save(name, header, rows):
    with (DATA/name).open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([round(float(x),5) if isinstance(x, (float,np.floating)) else x for x in row])


def interval(x,y):
    ordered = sorted(a/b for a,b in zip(x,y,strict=True))
    assert len(ordered)==9
    mid,lo,hi = ordered[4], ordered[1], ordered[7]
    label = ('material' if hi<.95 or lo>1.05 else
             'negligible' if lo>=.95 and hi<=1.05 else 'unresolved')
    return mid,lo,hi,label


def samples(level):
    data = {}
    with (DATA/f'O{level}.csv').open() as f:
        for r in csv.DictReader(f):
            k = (r['split'], int(r['n']), int(r['writes']), r['order'],
                 r['values'], r['owner'], r['mode'])
            row = data.setdefault(k, [])
            assert len(row)==int(r['round'])
            row.append(int(r['ns'])/int(r['reps']))
    assert len(data)==272 and all(len(x)==14 for x in data.values())
    return {k:v[5:] for k,v in data.items()}


def features(k):
    _,n,w,_,_,owner,mode = k
    copy = (mode=='snapshot' or owner=='shared') and w>0
    release = copy and owner=='unique'
    return [1,w,n*int(copy)] + ([n*int(release)] if mode=='snapshot' else [])


def fit(data,mode):
    keys = [k for k in data if k[0]=='train' and k[-1]==mode]
    x = np.array([features(k) for k in keys])
    y = np.array([median(data[k]) for k in keys])
    # Minimise relative squared error so large arrays don't dominate.
    beta,_,rank,_ = np.linalg.lstsq(x/y[:,None], np.ones(len(y)), rcond=None)
    assert rank==len(beta)
    return beta


def analyse(level):
    data = samples(level)
    coeff = {m:fit(data,m) for m in ['current','snapshot']}
    print(level,coeff)
    times, choices, effects = [], [], []
    errors = {m:[] for m in ['current','snapshot','checked']}
    for k,x in sorted(data.items()):
        split,n,w,order,kind,owner,mode = k
        pred,err = '',''
        def estimate(m):
            return np.dot(features((*k[:-1],m)),coeff[m])
        if mode!='validate':
            if mode=='checked':
                check = data[(*k[:5],'both','validate')]
                pred = estimate('snapshot' if split=='repeat' else 'current')+median(check)
            else:
                pred = estimate(mode)
            err = abs(pred/median(x)-1)
            if split in ['size','order','values']:
                errors[mode].append(err)
        times.append([level,*k,median(x),np.percentile(x,75)-np.percentile(x,25),pred,err])
        if mode=='current' and split in ['size','order','values']:
            ref = median(data[(*k[:-1],'snapshot')])
            chosen = 'current' if estimate('current') < estimate('snapshot') else 'snapshot'
            cost = median(x) if chosen=='current' else ref
            choices.append([level,*k[:-1],chosen,cost/min(ref,median(x))])
        def compare(factor,other):
            effects.append([level,factor,*k,'/'.join(map(str,other)),*interval(x,data[other])])
        if mode in ['current','checked']:
            compare('vs_snapshot',(*k[:-1],'snapshot'))
        if owner=='unique':
            compare('unique_vs_shared',(*k[:5],'shared',mode))
        if split in ['order','values','repeat','static']:
            compare('vs_spread',('train',n,w,'spread','random',owner,mode))
        if split=='train' and w==n:
            compare('dense_vs_sparse',('train',n,n//16,order,kind,owner,mode))
        if split=='train' and w==1 and n!=256:
            compare('length_vs_256',('train',256,1,order,kind,owner,mode))
    print('held-out median absolute relative errors', {k:median(v) for k,v in errors.items()})
    print('within 5%',sum(r[-1]<=1.05 for r in choices),'/',len(choices))
    return times,choices,effects


if __name__=='__main__':
    results = [analyse(level) for level in [1,3]]
    for i,(name,header) in enumerate([
        ('model','level split n writes order values owner mode ns iqr_ns predicted_ns abs_relative_error'),
        ('choices','level split n writes order values owner choice cost_over_best'),
        ('contrasts','level contrast split n writes order values owner mode denominator ratio lo hi effect')]):
        save(name+'.csv',header,[row for result in results for row in result[i]])
