"""Test a single model revision on fresh workloads after the caller diagnosis."""
from collections import defaultdict
import csv
import itertools
import random
from statistics import median
import subprocess as sp
import sys
import numpy as np

from bench import build, BUILD, DATA, MODES, sample
from analyse import features, fit, samples, save
from verify import initial, delta, MASK


def extended(k):
    return features(k)+[k[2] if k[-2]=='unique' else 0]


def refit(data):
    keys = [k for k in data if k[0]=='train' and k[-1]=='current']
    x = np.array([extended(k) for k in keys])
    y = np.array([median(data[k]) for k in keys])
    return np.linalg.lstsq(x/y[:,None],np.ones(len(y)),rcond=None)[0]


def run():
    build(record='fresh')
    rng = random.Random(7281)
    jobs = list(itertools.product([2048,16384,65536],[8,2,1]))+[(32768,8)]
    cases = list(itertools.product(jobs,['shared','unique'],MODES[:2]))
    rows = []
    for level in ['1','3']:
        with sp.Popen([BUILD/('measure'+level)],text=True,stdin=sp.PIPE,stdout=sp.PIPE) as p:
            for r in range(14):
                for (n,stride),owner,mode in rng.sample(cases,len(cases)):
                    reps = max(12,262144//n)
                    schedule = ','.join(map(str,range(0,n,stride)))
                    line = f'{n} {reps} random {owner} {MODES.index(mode)} {schedule}'
                    rows.append([level,r,n,stride,owner,mode,reps,*sample(p,line)])
            p.stdin.close()
            assert p.wait()==0
    save('fresh.csv','level round n stride owner mode reps ns value original',rows)


def analyse():
    data = defaultdict(list)
    with (DATA/'fresh.csv').open() as f:
        for r in csv.DictReader(f):
            n,stride,reps = int(r['n']),int(r['stride']),int(r['reps'])
            owner = r['owner']
            old = initial(n,'random',reps+3)
            assert int(r['original'])==(old if owner=='shared' else 0)
            assert int(r['value'])==(old+(reps+3)*delta(n,tuple(range(0,n,stride))))&MASK
            row = data[r['level'],n,stride,owner,r['mode']]
            assert len(row)==int(r['round'])
            row.append(int(r['ns'])/reps)
    assert len(data)==80 and all(len(x)==14 for x in data.values())
    rows = []
    for level in ['1','3']:
        train = samples(level)
        orig,extra,ref = fit(train,'current'),refit(train),fit(train,'snapshot')
        print(level,extra)
        for (l,n,stride,owner,m),vals in sorted(data.items()):
            if l!=level or m!='current':
                continue
            actual = median(vals[5:])
            snapshot = median(data[l,n,stride,owner,'snapshot'][5:])
            k = ('new',n,n//stride,'spread','random',owner,m)
            pred = [orig@features(k), extra@extended(k)]
            baseline = ref@features((*k[:-1],'snapshot'))
            errors = [abs(p/actual-1) for p in pred]
            regret = [(actual if p<baseline else snapshot)/min(actual,snapshot) for p in pred]
            rows.append([l,n,stride,owner,actual,snapshot,*pred,baseline,*errors,*regret])
        fresh = [r for r in rows if r[0]==level and r[1]!=32768]
        print('errors',*[median(r[i] for r in fresh) for i in [9,10]],
              'within 5%',*[sum(r[i]<=1.05 for r in fresh) for i in [11,12]])
    save('fresh-results.csv','level n stride owner current snapshot old_prediction revised_prediction ref_prediction old_error revised_error old_cost_ratio revised_cost_ratio',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        run()
    analyse()
