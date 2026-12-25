"""Reconstruct frozen nominations, paired ratios, diagnostic failures and session curves."""
from collections import defaultdict
from measure23 import *
from records23 import effort,costs,eligible

def med(xs):
    vals=[x for x in xs if x is not None]
    return st.median(vals) if vals else None

def timings():
    groups=defaultdict(list)
    for r in read(DATA/'pairs.json.gz')['rows']:
        if not r['rep']:continue
        times=dict(zip(r['order'],r['ns'],strict=True))
        ticks=r['ticks']
        quiet=not any(x for i,x in enumerate(ticks) if i not in (3,4))
        ratios=[x/y for x,y in zip(times[r['name']],times[r['task']+'-1'],strict=True)]
        groups[r['name'],r['pad']].append((ratios,quiet))
    rows=[]
    for (name,pad),obs in sorted(groups.items()):
        assert len(obs)==len(SEEDS['reserve'])-1
        classes=[st.median(v) for v in zip(*(x for x,q in obs))]
        quiet=[x for x,q in obs if q]
        quiet_score=st.geometric_mean(st.median(v) for v in zip(*quiet)) if quiet else None
        q1,_,q3=st.quantiles([st.geometric_mean(x) for x,q in obs],method='inclusive')
        rows.append(dict(candidate=name,pad=pad,ratio=st.geometric_mean(classes),q1=q1,q3=q3,
                         quiet=len(quiet),restricted=quiet_score,worst=max(classes),
                         **{f'c{i}':x for i,x in enumerate(classes)}))
    return rows

def metrics(r):
    ds=r['diag']
    flags={f for d in ds for f in d['flags']}
    extra=r['task']=='runs'
    live,slots=[sum(v[f] for v in ds[:2]) for f in ('live','slots')]
    return dict(live=live,slots=slots,storage=int(slots<=(2 if r['task']=='partition' else 3)*live+160),
                compliance=int(not flags),copyFail=int('shared indexed update volume' in flags),
                ctorFail=int('constructor traffic' in flags),failedCalls=sum(v['failures'] for v in ds),
                **{f:sum(d[f] for d in ds) for f in ['writes','copied','shared','ctors','pushes','grows','moved']})

def pool(timings):
    placed=read(DATA/'placements.json.gz')
    groups=defaultdict(list)
    for x in timings:groups[x['candidate']].append(x)
    for k,job in JOBS.items():
        for (i,a),r in zip(completed(k),meta(k),strict=True):
            name=r['id']
            assert name==label(k,i)
            rows=groups[name]
            vals=[v['ratio'] for v in rows]
            quiet=[v['restricted'] for v in rows]
            d=metrics(r)
            full=int(len(rows)==4 and placed[name]['complete'])
            yield dict(key=k,task=job['task'],arm=job['arm'],block=job['block'],i=i,candidate=name,
                       name=a['name'],end=a['end'],training=a['score'],proved=int('proof' in a),
                       trainStorage=int(a['storage']),trainFlags='|'.join(a.get('flags',[])),
                       blocked=int(a['blocked']),source=a['sha'],c=r['c'],worker=r['build']['worker'],
                       bytes=r['build']['bytes'],text=r['build']['text'],**d,
                       pads=len(rows),complete=full,first=vals[0],ratio=med(vals),lo=min(vals),hi=max(vals),
                       worst=max(v['worst'] for v in rows),reversal=int(min(vals)<1<max(vals)),
                       quiet=med(quiet),quietRobust=int(full and all(quiet) and d['storage'] and max(quiet)<=.95),
                       parity=int(full and d['storage'] and max(vals)<=1),
                       robust=int(full and d['storage'] and max(vals)<=.95))

def points(rows,noms):
    lookup={r['candidate']:r for r in rows}
    for n in noms:
        r=lookup.get(n['candidate'],{})
        j=JOBS[n['key']]
        names=['storage','compliance','ratio','lo','hi','worst','parity','robust','slots','bytes','complete','reversal']
        yield dict(task=j['task'],arm=j['arm'],block=j['block'],**n,
                   **{f:r.get(f) for f in names},
                   compliantSuccess=int(bool(r.get('robust') and r['compliance'])))

def sessions(rows,points):
    for k,j in JOBS.items():
        rs=[r for r in rows if r['key']==k]
        ns=[n for n in points if n['key']==k and n['gate']=='V' and n['point'].isdigit()]
        hit=next((n for n in ns if n['robust']),None)
        last=ns[-1]
        alt=next(n for n in points if n['key']==k and n['point']==str(j['limit']) and n['gate']=='free')
        blocked=[r for r in rs if r['blocked'] and r['proved']]
        yield dict(key=k,task=j['task'],arm=j['arm'],block=j['block'],tested=len(rs),
                   distinct=len({r['worker'] for r in rs}),proved=len({r['worker'] for r in rs if r['proved']}),
                   violations=sum(1-r['compliance'] for r in rs),over=sum(1-r['storage'] for r in rs),
                   copyFail=sum(r['copyFail'] for r in rs),ctorFail=sum(r['ctorFail'] for r in rs),
                   firstHit=int(hit['point']) if hit else None,charge=int(hit['point']) if hit else j['limit'],
                   attemptsAtHit=hit['attempts'] if hit else None,workersAtHit=hit['distinct'] if hit else None,
                   candidate=last['candidate'],name=last['name'],score=last['ratio'],low=last['lo'],high=last['hi'],
                   storage=last['storage'],compliant=last['compliance'],success=last['robust'] or 0,
                   free=alt['candidate'],freeScore=alt['ratio'],freeSuccess=alt['robust'] or 0,
                   blockedProofs=len(blocked),lost=sum(r['robust'] for r in blocked))

def aggregate(points):
    grouped=defaultdict(list)
    for x in points:grouped[x['task'],x['arm'],x['gate'],x['point']].append(x)
    for (t,a,g,point),vs in sorted(grouped.items()):
        yield dict(task=t,arm=a,gate=g,point=point,reached=len(vs),
                   delivered=sum(bool(x['candidate']) for x in vs),
                   score=med(x['ratio'] for x in vs),workers=med(x['distinct'] for x in vs),
                   **{s:sum(x[s] or 0 for x in vs) for s in
                      ('complete','storage','compliance','parity','robust','compliantSuccess')})

def analyse(check=False):
    costs(check)
    times=timings()
    rows=list(pool(times))
    choices=nominations()
    ns=list(points(rows,choices))
    for f,xs in [('choices',choices),('ratios',times),('candidates',rows),('points',ns),
                 ('aggregate',aggregate(ns)),('sessions',sessions(rows,ns))]:publish(f,xs,check)


if __name__=='__main__':
    from comparisons import compare
    analyse('--check' in sys.argv)
    compare('--check' in sys.argv)
