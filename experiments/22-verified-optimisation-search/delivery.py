"""Describe individual deliveries and supplemental command-cost cuts."""
from results import performance, candidates, checkpoints
from choices import put, nominate
from reserve import metadata, STEPS
from inspect_study import ids, attempts, read


def histories(points,rows):
    by_key={(v['id'],v['i']):v for v in rows}
    for k in sorted(ids()):
        def point(t,g):
            return next(x for x in points if x['id']==k and x['point']==str(t) and x['gate']==g)
        for g in 'TV':
            curve=[point(t,g) for t in STEPS]
            last=curve[-1]
            def first(kind):
                return next((int(x['point']) for x in curve if x[kind]),None)
            v=by_key[k,last['selected']]
            ref=metadata(last['task'])['1']['linked']
            tied=[x for x in rows if x['id']==k and x['worker']==v['worker'] and x['verified']]
            yield dict(id=k,gate=g,selected=last['selected'],name=last['name'],route=last['route'],
                       firstVerifiedWorker=min([x['seconds'] for x in tied],default=None),
                       **{'t'+str(t):x['median'] for t,x in zip(STEPS,curve)},
                       parityAt=first('parity'),robustAt=first('robust'),
                       robustFinal=last['robust'],low=last['lo'],high=last['hi'],worst=last['worst'],
                       relativeFirst=last['relative_first'],sparseSlots=last['sparse_slots'],
                       workerBytes=v['code'],referenceBytes=ref['bytes'],tested=point(300,'T')['count'],
                       verified=point(300,'V')['count'],sameAsReference=int(v['worker']==ref['worker']))


def command_cuts(scores):
    # Supplemental, conditional on search paths. No change to the primary budget.
    for k in sorted(ids()):
        r=read(k)
        spent=0
        times={}
        for i,a in enumerate(r['attempts'],1):
            spent+=sum(end-start for tag,start,end,status in a['steps'])
            times[i]=spent
        for cap in (10,30,60,120):
            ready=[(i,a) for i,a in attempts(r) if times[i]<=cap]
            n,manual=nominate(r,ready,'V',ready[-1][1]['end'] if ready else 0)
            assert not manual
            score=scores.get(f'{k}-{n}',{}).get('first')
            yield dict(id=k,cap=cap,spent=spent,exhausted=int(spent>=cap),selected=n,
                       verified=sum('proof' in a for i,a in ready),first=score)


def summaries(check):
    scores,_=performance()
    rows=candidates(scores)
    put('deliveries',list(histories(checkpoints(rows),rows)),check)
    put('command-cuts',list(command_cuts(scores)),check)


if __name__=='__main__':
    import sys
    summaries('--check' in sys.argv)
