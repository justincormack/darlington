"""Placement and sibling sensitivity of the frozen live nominees."""
from analyse27 import *

def clean_ratio(id,base,pad):
    pairs=list(zip(placement(id,pad)['samples'],placement(base,pad)['samples'],strict=True))
    clean=[gm(x/y for x,y in zip(times(l['rows']),times(r['rows'])))
           for l,r in pairs if not (l['sibling'] or r['sibling'])]
    return median(clean) if clean else None,len(clean)

def sensitivities():
    out=[]
    for j in jobs():
        if j[2]=='R':continue
        r=outcome(j)
        base=reference(*j[:2])
        choices=[clean_ratio(r['id'],base,p) for p in PADS]
        clean=gm(x for x,n in choices) if all(n for x,n in choices) else None
        out.append(dict(k=key(*j),id=r['id'],seeds0=choices[0][1],seeds32=choices[1][1],
                        ratio=r['ratio'],clean=clean,relative=clean/r['ratio'] if clean else None))
    table(DATA/'clean.csv',map(roundall,out))
    print('Pairs retained',sum(r['seeds0']+r['seeds32'] for r in out))
    print('Wins',sum(r['clean']!=None and r['clean']<=0.95 for r in out))
    print('Largest proportional change',max(abs(r['relative']-1) for r in out if r['relative']))
    print('Median proportional change',median(abs(r['relative']-1) for r in out if r['relative']))
if __name__=='__main__':sensitivities()
