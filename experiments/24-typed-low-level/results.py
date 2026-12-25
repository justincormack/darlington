"""Reconstruct checkpoint results and within-block contrasts without reserve reselection."""
from audit24 import *
from collections import defaultdict

def ratios():
    groups=defaultdict(list)
    for row in read(DATA/'pairs.json.gz')['rows']:
        if not row['rep']:continue
        ns=dict(zip(row['order'],row['ns'],strict=True))
        xs=[x/y for x,y in zip(ns[row['name']],ns[REF[row['task']]],strict=True)]
        quiet=not any(x for i,x in enumerate(row['ticks']) if i not in [3,4])
        groups[row['name'],row['pad']].append((xs,quiet))
    for (n,p),obs in sorted(groups.items()):
        assert len(obs)==7
        v=[st.median(col) for col in zip(*(xs for xs,q in obs))]
        quiet=[xs for xs,q in obs if q]
        q1,_,q3=st.quantiles([st.geometric_mean(xs) for xs,q in obs],method='inclusive')
        yield dict(name=n,pad=p,ratio=st.geometric_mean(v),q1=q1,q3=q3,quietPairs=len(quiet),
            quiet=st.geometric_mean(st.median(col) for col in zip(*quiet)) if quiet else None,
            **{f'c{i}':x for i,x in enumerate(v)})

def candidates(timings):
    for k in [*JOBS,*CONTROLS,*EXTRA]:
        t=task(k) if k not in EXTRA else 'runs'
        for b in meta(k):
            cases=[r for g in b['diag'] for r in g['rows']]
            flags=[x for g in b['diag'] for x in g['flags']]
            n=b['id']
            a=trial(k)['attempts'][b['i']-1] if k in JOBS else {}
            vs=[r for r in timings if r['name']==n]
            scores=[r['ratio'] for r in vs]
            quiet=[r['quiet'] for r in vs if r['quiet']]
            worst=max((r[f'c{i}'] for r in vs for i in range(16)),default=None)
            yield dict(name=n,key=k,task=t,proved=int(bool(b['ax'])),end=a.get('end'),training=a.get('score'),
                warnings=len(a.get('flags',[])),blocked=int(a.get('blocked',False)),
                calls=len(cases),violations=len(flags),compliant=int(not flags),
                **{f:sum(r[f] for r in cases) for f in meter.FIELDS[:-1]},
                sha=b['source'],worker=b['build']['worker'],size=b['build']['bytes'],text=b['build']['text'],
                lo=min(scores,default=None),hi=max(scores,default=None),ratio=st.median(scores) if scores else None,
                worst=worst,quiet=st.median(quiet) if len(quiet)==4 else None)

def points(rows):
    for k in JOBS:
        for n in choices(k):
            r=rows.get(n['nominee'],{})
            yield dict(**n,success=int(bool(r.get('compliant') and r['proved'])),
                       **{f:r.get(f) for f in ('compliant','violations','size','ratio','lo','hi','worst')})

def sessions(pts,eff):
    for e in eff:
        k=e['key']
        sub=[r for r in pts if r['key']==k and r['gate']=='V']
        final=sub[-1]
        free=next(r for r in pts if r['key']==k and r['gate']=='free' and r['cut']==LIMIT)
        hit=next((r for r in sub if r['success']),{})
        yield dict(key=k,task=e['task'],arm=e['arm'],block=e['block'],ever=int(bool(hit)),charge=hit.get('cut',LIMIT),
                   attempts=hit.get('attempts'),workers=hit.get('workers'),free=free['nominee'],freeSuccess=free['success'],
                   **{f:final[f] for f in ('nominee','success','violations','ratio','lo','hi','worst','size')})

def contrasts(final,timings):
    for t in TASKS:
        for block in (1,2,3):
            for a,b in [('A','B'),('B','C'),('A','C')]:
                x,y=[next(r for r in final if r['task']==t and r['arm']==arm and r['block']==block) for arm in (a,b)]
                times=[[r['ratio'] for r in timings if r['name']==item['nominee']] for item in [x,y]]
                v=[l/r for l,r in zip(*times)]
                win='missing'
                if len(v)==4 and x['success'] and y['success']:
                    win=a if max(v)<=.95 else b if min(v)>=1/.95 else 'unresolved'
                yield dict(task=t,block=block,left=a,right=b,lo=min(v,default=None),hi=max(v,default=None),
                           faster=win,flip=int(min(v)<1<max(v)) if v else None)

def analyse(check=False):
    effort_rows,attempts=zip(*(effort(k) for k in JOBS))
    timings=list(ratios())
    rows={r['name']:r for r in candidates(timings)}
    ps=list(points(rows))
    final=list(sessions(ps,effort_rows))
    for name,data in [('effort',effort_rows),('attempts',itertools.chain.from_iterable(attempts)),
                      ('ratios',timings),('candidates',rows.values()),('points',ps),
                      ('sessions',final),('contrasts',contrasts(final,timings))]:publish(name,data,check)
if __name__=='__main__':analyse('--check' in sys.argv)
