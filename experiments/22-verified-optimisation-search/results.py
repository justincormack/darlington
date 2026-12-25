"""Aggregate paired observations. Reports conditional scores with explicit coverage."""
from collections import defaultdict
import statistics as st
import sys

from choices import nominations, put
from evaluate import packed, label
from reserve import metadata, STEPS
from inspect_study import ids,attempts,read


def performance():
    times=packed('reserve')
    meta=packed('placements')
    pairs=defaultdict(list)
    for r in times['rounds']:
        if r['rep']==0:continue
        name=r['id']
        pairs[name,r['pad']].append([a/b for a,b in zip(r['ns'][name],r['ns'][r['base']],strict=True)])
    scores={}
    per_pad=[]
    for key,rows in sorted(pairs.items()):
        name,p=key
        medians=[st.median(xs) for xs in zip(*rows)]
        score=st.geometric_mean(medians)
        values=[st.geometric_mean(v) for v in rows]
        q1,_,q3=st.quantiles(values,method='inclusive')
        per_pad.append(dict(candidate=name,pad=p,ratio=score,q1=q1,q3=q3,
                            **{'c'+str(i):medians[i] if i<len(medians) else None for i in range(10)}))
        scores.setdefault(name,[]).append((score,max(medians)))
    summaries={}
    for name,rows in scores.items():
        aggs=[v for v,_ in rows]
        v=meta.get(name)
        complete=bool(v and v['stable'] and v['positions']==4 and len(rows)==4)
        summaries[name]=dict(first=aggs[0],median=st.median(aggs),lo=min(aggs),hi=max(aggs),
                             worst=max(x for _,x in rows),pads=len(aggs),complete=int(complete),
                             reversal=int(min(aggs)<1<max(aggs)),parity=int(complete and max(aggs)<=1),
                             robust=int(complete and max(aggs)<=.95),
                             sparse_slots=v['capacity'][0]['slots'] if v and v['capacity'] else None)
    return summaries,per_pad


def candidates(scores):
    rows=[]
    empty={x:None for x in next(iter(scores.values()))}
    for k in ids():
        r=read(k)
        builds=metadata(k)
        for i,a in attempts(r):
            name=label(k,i)
            b=builds[str(i)]
            linked=b['linked']
            rows.append(dict(id=k,i=i,candidate=name,arm=r['arm'],task=r['task'],name=a['name'],
                             route=a['route'],verified=int('proof' in a),seconds=a['end'],training=a['score'],
                             source=a['sha'],c=b['c'],binary=linked['bench'],worker=linked['worker'],
                             code=linked['bytes'],text=linked['text'],**scores.get(name,empty)))
    return rows


def checkpoints(rows):
    by_id={v['candidate']:v for v in rows}
    out=[]
    for x in nominations():
        k=x['id']
        v=by_id.get(label(k,x['selected']))
        seen=[r for r in rows if r['id']==k and r['seconds']<=x['stamp'] and
              (x['gate']=='T' or r['verified'])]
        others=[r['first'] for r in seen if r['first']]
        best=min(others,default=None)
        keys=['first','median','lo','hi','worst','reversal','complete','parity','robust','sparse_slots']
        out.append(dict(**x,**{f:v[f] if v else None for f in keys},pool=len(others),
                        best_first=best,relative_first=v['first']/best if v and best else None))
    return out


def aggregate(points):
    for t in ['compact','fifo']:
        for gate in 'TV':
            for arm in 'ABCD':
                for step in [*map(str,STEPS),'n5','n20','n50']:
                    g=[r for r in points if (r['task'],r['gate'],r['arm'],r['point'])==(t,gate,arm,step)]
                    passed=[r for r in g if r['median'] is not None]
                    def median(k):return st.median([r[k] for r in passed]) if passed else None
                    yield dict(task=t,arm=arm,gate=gate,point=step,reached=len(g),available=len(passed),
                               score=median('median'),best_first=median('best_first'),
                               amount=sum(r['count'] for r in g),workers=sum(r['distinct'] for r in g),
                               **{key:sum(r[key] for r in passed) for key in ['complete','parity','robust','reversal']})


def counts(rows):
    for k in ids():
        rs=[r for r in rows if r['id']==k]
        for gate in 'TV':
            g=[r for r in rs if gate=='T' or r['verified']]
            scores=[v['first'] for v in g if v['first'] is not None]
            # Descriptive greedy bins separated by >5% from the fastest in each bin.
            bins=[]
            for score in sorted(scores):
                if not bins or score>bins[-1]*1.05:
                    bins.append(score)
            yield dict(id=k,gate=gate,submitted=len(read(k)['attempts']),measured=len(g),
                       **{f:len({v[f] for v in g}) for f in ['source','c','binary','worker']},
                       observed=len(scores),bands=len(bins),below95=len({v['worker'] for v in g
                                              if v['first'] is not None and v['first']<=0.95}))


def analyse(check=False):
    scores,pads=performance()
    rows=candidates(scores)
    points=checkpoints(rows)
    for name,records in [('ratios',pads),('candidates',rows),('checkpoints',points),
                         ('aggregate',list(aggregate(points))),('counts',list(counts(rows)))]:
        put(name,records,check)


if __name__=='__main__':analyse('--check' in sys.argv)
