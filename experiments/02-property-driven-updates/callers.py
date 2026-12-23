"""Matched caller contrasts with verification of original and updated values."""
import csv
import itertools
import random
from statistics import median
import subprocess as sp
import sys

from bench import build, BUILD, DATA, MODES, check_events, sample
from verify import initial, delta, MASK
from analyse import save, interval, features, fit, samples

CALLERS = ['retain','early','required']
JOBS = list(itertools.product([256,4096,32768],['sparse','dense'],CALLERS,MODES[:3]))


def run():
    build('pipeline')
    rng = random.Random(728)
    rows = []
    for level in ['probe','1','3']:
        exe = BUILD/('pipeline'+level)
        if level!='probe':
            sp.run([exe,'test'],check=True)
        with sp.Popen([exe],text=True,stdin=sp.PIPE,stdout=sp.PIPE) as p:
            for r in range(1 if level=='probe' else 14):
                for n,pattern,caller,mode in rng.sample(JOBS,len(JOBS)):
                    reps = 1 if level=='probe' else max(12,262144//n)
                    line = f'{n} {reps} {pattern} {CALLERS.index(caller)} {MODES.index(mode)}'
                    ans = sample(p,line)
                    rows.append([level,r,n,pattern,caller,mode,reps,*ans[-4:],' '.join(ans[:-4])])
            p.stdin.close()
            assert p.wait()==0
    save('pipeline.csv','level round n pattern caller mode reps update_ns total_ns old new events',rows)


def analyse():
    data = {}
    with (DATA/'pipeline.csv').open() as f:
        for r in csv.DictReader(f):
            n, reps, level = int(r['n']),int(r['reps']),r['level']
            pattern,caller,mode = r['pattern'],r['caller'],r['mode']
            indices = tuple(range(0,n,16 if pattern=='sparse' else 1))
            old = initial(n,'random',reps+3)
            assert old == int(r['old'])
            assert (old+delta(n,indices)*(reps+3))&MASK == int(r['new'])
            if level=='probe':
                owner = 'unique' if caller=='early' else 'shared'
                check_events(('',n,len(indices),'','',owner,mode),r['events'].split(),reps+3)
                continue
            for scope in ['update','total']:
                k = level,n,pattern,caller,mode,scope
                vals = data.setdefault(k,[])
                assert len(vals)==int(r['round'])
                vals.append(int(r[scope+'_ns'])/reps)
    results = []
    for level in ['1','3']:
        kernel = samples(level)
        coeff = {m:fit(kernel,m) for m in MODES[:2]}
        for n,pattern,caller,mode in JOBS:
            w = n//16 if pattern=='sparse' else n
            owner = 'unique' if caller=='early' else 'shared'
            selected = 'current' if mode=='checked' else mode
            def predict(o):
                k = ('train',n,w,'spread','random',o,selected)
                return sum(x*b for x,b in zip(features(k),coeff[selected]))
            pred = predict(owner)
            if mode=='checked':
                pred += median(kernel['train',n,w,'spread','random','both','validate'])
            for scope in ['update','total']:
                x = data[level,n,pattern,caller,mode,scope][5:]
                base = data[level,n,pattern,'retain',mode,scope][5:]
                ref = data[level,n,pattern,caller,'snapshot',scope][5:]
                results.append([level,n,pattern,caller,mode,scope,median(x),pred if scope=='update' else '',
                                predict(owner)-predict('shared'),median([a-b for a,b in zip(x,base)]),
                                *interval(x,base),*interval(x,ref)])
    save('caller-results.csv','level n pattern caller mode scope ns prediction delta_prediction delta_observed vs_retain lo hi effect vs_snapshot ref_lo ref_hi ref_effect',results)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        run()
    analyse()
