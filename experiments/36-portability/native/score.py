"""From the experiment directory, score native logs and pair with frozen AMD64."""
import csv, json, sys, random
from pathlib import Path
from statistics import median

here=Path('native')
classes='dense sparse short carry error kernel'.split()
manifest=json.loads((here/'manifest.json').read_text())
links={(r['group'],r['tag'],r['pad']):r for r in manifest if 'tag' in r}

def read(name):
    rows={}
    steal=0
    with (here/(name+'.csv')).open() as f:
        for r in csv.DictReader(f):
            g,b,p,t=r['group'],int(r['block']),int(r['pad']),r['tag']
            key=(g,b,p,t)
            assert key not in rows and p in (0,32)
            label='ref' if t=='dup' else t
            origin='supplement' if t.endswith('Alt') else 'early' if t.endswith('dual') else g
            assert r['hash']==links[origin,label,p]['hash']
            assert int(r['seed'])==dict(calibrate=3623,train=36180).get(name,360700+b)
            rows[key]=[int(r[c]) for c in classes]
            assert min(rows[key])>0
            steal+=int(r['steal_ticks'])
    print(name,len(rows),'samples, steal ticks',steal)
    return rows

def pairs(rows,g,t,base,n=9):
    return [[ [a/b for a,b in zip(rows[g,i,p,t],rows[g,i,p,base])]
              for i in range(1,n+1)] for p in (0,32)]

def stats(rows,g,t,base,n=9):
    return [[median(v) for v in zip(*samples)] for samples in pairs(rows,g,t,base,n)]

def passes(ratios):
    return all(r[0]<.95 and max(r[:4])<=1.05 for r in ratios)

def preflight():
    checks=(here/'check.log').read_text().splitlines()
    assert checks==[f"{r['file']} {r['hash']} {r['oracle']}" for r in manifest if 'oracle' in r]
    print('correctness',len(checks))
    calibration=read('calibrate')
    assert len(calibration)==36
    for r in stats(calibration,'early','dup','ref'):
        print('duplicate',*[round(x,4) for x in r])
        assert max(abs(1-x) for x in r[:4])<=.05
    training=read('train')
    assert len(training)==24
    for t in ['Aactive','Dactive']:
        ratios=stats(training,'late',t+'Alt',t,3)
        print(t,'nominate',passes(ratios))
        for r in ratios: print(*[round(x,4) for x in r])
    return training
