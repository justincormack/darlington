"""Compact review material. Contracts alone cannot distinguish flat and blocked code."""
from lineage import *
def classify(source):
    lines=source.splitlines()
    def sample(pattern):
        return ' '.join(l.strip()[:115] for l in lines if re.search(pattern,l))[:250]
    return dict(
        allocation=sample(r'Array\.(replicate|emptyWithCapacity|mkEmpty)|mkArray|Array\.range'),
        indexing=sample(r'\&\&\&|\bslot\b|\bwrap\b|offset|Index '),
        updates=sample(r'\.setIfInBounds|\.set!? |\[[^\]]+\] :=|\.write |\.put |\.modify '),
        dispatch=sample(r'\buseMask\b|def batched |Group\.drain|\.drain k '),
        blocks=sample(r'\bArray Nat ×|[a-zA-Z0-9_] *: Array Nat$|structure (Blocks|Store|Buffer)|/ 2|/2'))
def strategy_rows(ks):
    out=[]
    for k in ks:
        r=readrun(k)
        for i,(g,(_,src)) in enumerate(zip(grades(k),r['drafts'],strict=True),1):
            if not g['ok']:continue
            b=runpath(k)/f'build{i}.json'
            trace=dispatch_result(load(b)).get('ok') if b.exists() else None
            marks=classify(src)
            out.append(dict(draft=k+'-'+str(i),task=r['stage'],inherited=int(g['time']==0),
                            traced=trace,**marks))
    return out
if __name__=='__main__':
    ks=[k for s in stages for k in sorted(labels(s)) if (runpath(k)/'grades.json.gz').exists()]
    rows=strategy_rows(ks)
    table(D/'strategies.csv',rows)
    for row in rows:
        if row['inherited'] or row['traced']==False or not row['updates'] or not row['allocation'] or (row['task'] in ['both','blocks','merge'] and not row['blocks']):
            print(row['draft'],'prior' if row['inherited'] else 'review')
