"""Deterministic paired estimates. No selection on confirmation."""
import csv, statistics, pathlib, random, sys

weights=dict(point=.40,range=.25,churn=.30,control=.05)
limits=dict(cpu=1.12,wall=1.25,peak=1.15,size=1.10,writes=1.15)
mean=statistics.mean
med=statistics.median

def estimate(paths,n):
    pairs={}
    for path in paths:
        for row in csv.DictReader(open(path)):
            if row['phase']=='done' and int(row['rep'])>=0:
                key=row['class'],row['history'],int(row['rep'])
                arms=pairs.setdefault(key,{})
                assert row['arm'] not in arms
                arms[row['arm']]=row
    histories=sorted({h for c,h,r in pairs})
    assert len(histories)==2 and len(pairs)==len(weights)*len(histories)*n
    raw={}
    for k,arms in pairs.items():
        x,y=arms['0'],arms['1']
        assert x['digest']==y['digest'] and x['ops']==y['ops']
        raw[k]={m:int(y[m])/int(x[m]) for m in limits}
    def ratio(c,h,m,sample=range(n)):
        return med(raw[c,h,i][m] for i in sample)
    data={(c,h,m):ratio(c,h,m) for c in weights for h in histories for m in limits}
    for c in weights:
        for m in limits:
            data[c,'mean',m]=mean(data[c,h,m] for h in histories)
    scores=[sum(w*data[c,h,'cpu'] for c,w in weights.items()) for h in histories]
    failures=[f'{c}-{m}' for c in weights for m in limits if data[c,'mean',m]>limits[m]]
    if max(scores)>=1: failures.append('population')
    if mean(scores)>.95: failures.append('margin')
    # Resample whole repetition blocks within each fixed population.
    rng=random.Random(378)
    boot=[]
    for _ in range(2000):
        bypop=[]
        for h in histories:
            sample=rng.choices(range(n),k=n)
            bypop.append(sum(w*ratio(c,h,'cpu',sample) for c,w in weights.items()))
        boot.append(mean(bypop))
    boot.sort()
    return (mean(scores),*scores,boot[50],boot[1949],*(data[c,'mean','cpu'] for c in weights),
            '+'.join(failures) or 'pass'), data

if __name__=='__main__':
    folder=pathlib.Path(sys.argv[1])
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['id','cost','population1','population2','low','high',*weights,'decision'])
    with (folder/'metrics.csv').open('w') as f:
        detail=csv.writer(f,lineterminator='\n')
        detail.writerow(['id','class','history',*limits])
        for name in sorted({p.stem.split('_')[0] for p in folder.glob('*_*.csv')}):
            stats,data=estimate(sorted(folder.glob(name+'_*.csv')),7)
            out.writerow([name,*[round(x,6) for x in stats[:-1]],stats[-1]])
            for c,h in sorted(set((c,h) for c,h,m in data)):
                detail.writerow([name,c,h,*[round(data[c,h,m],6) for m in limits]])
