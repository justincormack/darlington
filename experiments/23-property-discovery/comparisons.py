"""Block-level contrasts and cumulative effort. The table order describes the tasks, not launch order."""
from records23 import *
from collections import defaultdict
from itertools import combinations

def contrasts(rows,ratios):
    pads=defaultdict(list)
    for r in ratios:pads[r['candidate']].append(float(r['ratio']))
    arms=['A','B','C','D','E','F1','F2']
    for t in ('compact','partition','runs'):
        pairs=list(combinations(arms,2))
        if t=='partition':pairs.append(('N','Y'))
        for a,b in pairs:
            for block in '123':
                left,right=[rows[block+x+'-'+t] for x in (a,b)]
                ps=[pads[r['candidate']] for r in (left,right)]
                ratios=[x/y for x,y in zip(*ps)]
                result='missing'
                if len(ratios)==4 and left['storage']==right['storage']=='1':
                    result=a if max(ratios)<=.95 else b if min(ratios)>=1/.95 else 'unresolved'
                yield dict(task=t,block=block,left=a,right=b,first=left['candidate'],second=right['candidate'],
                           relative=float(left['score'])/float(right['score']) if ratios else None,
                           min=min(ratios,default=None),max=max(ratios,default=None),
                           flips=int(min(ratios)<1<max(ratios)) if ratios else None,
                           faster=result,deltaCharge=int(left['charge'])-int(right['charge']))

def cumulative(rows):
    commands=records(DATA/'effort.csv')
    for a in ['A','B','C','D','E','F1','F2','N','Y']:
        seen=[]
        for t in ['compact','partition','runs']:
            subset=[r for r in commands if r['task']==t and r['arm']==a]
            if not subset:continue
            seen+=subset
            vs=[rows[r['key']] for r in seen]
            yield dict(arm=a,through=t,n=len(seen),success=sum(int(r['success']) for r in vs),
                       ever=sum(bool(r['firstHit']) for r in vs),charge=sum(int(r['charge']) for r in vs),
                       workers=sum(int(r['distinct']) for r in vs),counters=sum(bool(r['output']) for r in seen),
                       **{f:sum(float(r[f] or 0) for r in seen) for f in
                          ['elapsed','attempts','steps','source','proof','build','tests','diagnostic','output','uncached','cached']})

def compare(check=False):
    rows={r['key']:r for r in records(DATA/'sessions.csv')}
    publish('contrasts',contrasts(rows,records(DATA/'ratios.csv')),check)
    publish('cumulative',cumulative(rows),check)

if __name__=='__main__':compare('--check' in sys.argv)
