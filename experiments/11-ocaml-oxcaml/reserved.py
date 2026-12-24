"""Freeze the selection first. Verify the tested sources before sampling."""
from tools11 import WORK,read,save,sha
from measure11 import sample,analyse,SOURCES,CASES,KEY,bench,median,key
import sys
from collections import defaultdict

SELECT=['A-packed','A-reuse','A-edit','B3-packed','B3-reuse','B3-edit','C3-edit']
SOURCES['reserved']=[s+'-pair' for s in SELECT]
CASES['reserved']=[(c,w,s,m,q,l,'even') for w,s,q,l in
                   [(1009,13,2,1),(3072,1,4,0),(5887,3,1,1)]
                   for c in ('early','required','audit') for m in ('scan','distinct','mixed')]


def check(freeze):
    tests={}
    for stage in ['service','storage','owners','edits']:
        for row in read(stage+'-tests'):
            if row['ids']=='pair' and row['traces']=='34':
                tests[row['label']]=row['binary']
    rows=[]
    for stage in ['service','storage','owners','edits']:
        for r in read(stage+'-build'):
            label=r['label']
            if label in [s+'-normal' for s in SELECT]:
                assert r['binary']==sha(WORK/label/'grid')==tests[label]
                rows.append([label,r['source'],r['binary']])
    assert len(rows)==len(SELECT)
    if freeze:
        save('frozen','label source binary',rows)
    else:
        assert [r[:2] for r in rows]==[[r['label'],r['source']] for r in read('frozen')]


def score():
    times=defaultdict(list)
    for row in read('reserved'):
        times[key(row),row['source'],int(row['reps'])].append(int(row['ns']))
    pairs=[('A-reuse','A-packed'),('B3-reuse','B3-packed'),('A-edit','A-packed'),
           ('B3-edit','B3-packed'),('C3-edit','B3-edit'),('C3-edit','B3-packed')]
    cases=[]
    scores=[]
    for x,y in pairs:
        for n in [1,16]:
            ratios=[]
            for k in CASES['reserved']:
                a,b=[times[k,s+'-pair',n][5:] for s in [x,y]]
                r=bench.run.ratio(a,b)
                cases.append([x,y,n,*k,*map(lambda t:round(t,4),r)])
                ratios.append(r[0])
            scores.append([x,y,n,round(median(ratios),4),round(min(ratios),4),
                           round(max(ratios),4),sum(t<.95 for t in ratios),sum(t>1.05 for t in ratios)])
    save('paired','x y reps '+KEY+' ratio lo hi',cases)
    save('score','x y reps median best worst wins losses',scores)


if __name__=='__main__':
    if '--freeze' in sys.argv:
        check(True)
    else:
        if '--analyse' not in sys.argv:
            check(False)
            sample('reserved')
        analyse('reserved')
        score()
