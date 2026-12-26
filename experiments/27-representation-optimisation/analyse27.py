"""Paired gains, contrasts, checker interventions, attempts and resource observations."""
from reserve27 import *
import math
from statistics import geometric_mean as gm,median
from collections import Counter
from functools import cache

@cache
def nominations():return read(DATA/'nominations.json')
@cache
def reserve_data():return read(DATA/'reserve.json.gz')['records']
@cache
def replay_data():return read(DATA/'replay.json.gz')['records']

def placement(i,p):return reserve_data()[i]['placements'][str(p)]
def ratios(i,start,cold=False):
    def score(s):
        if not cold:return times(s['rows'])
        return [f for k,f,t,c in sorted(s['rows'][:4])]
    def one(p):
        pairs=zip(placement(i,p)['samples'],placement(start,p)['samples'],strict=True)
        return median(gm(x/y for x,y in zip(score(l),score(r))) for l,r in pairs if l['seed']==r['seed'])
    return [one(p) for p in PADS]
def roundall(d):
    return {k:round(x,6) if isinstance(x,float) else x for k,x in d.items()}

def outcome(job,mode='live',lim=LIMIT):
    t,arm,v,b,cpu=job
    k=key(*job)
    n=nominations()[k]
    i=n['picks'][mode+str(lim)]
    id=resolve(k,i)
    ok=id is not None and 'failure' not in reserve_data()[id]
    row=dict(k=k,task=t,arm=arm,activity=v,block=b,mode=mode,lim=lim,id=id,ok=ok,
             changed=i not in (None,-1),family=n['attempts'][i]['family'] if i not in (None,-1) else '',
             gain=None,ratio=None,ratio0=None,ratio32=None,common=None,first=None,improved=False)
    if not ok or v=='R':return row
    start=reference(t,arm)
    w=ratios(id,start)
    return dict(row,gain=-math.log(gm(w)),ratio=gm(w),ratio0=w[0],ratio32=w[1],
                common=gm(ratios(id,reference(t,'H'))),first=gm(ratios(id,start,True)),improved=gm(w)<=0.95)

def contrasts(rows):
    keyed={(r['task'],r['arm'],r['activity'],r['block']):r for r in rows}
    for t,b,other in itertools.product(('compact','bitmap'),(1,2,3),'AM'):
        pair=[keyed[t,a,v,b] for v in 'DL' for a in ('H',other)]
        complete=all(r['ok'] for r in pair)
        h,a,y,z=[r['gain'] or 0.0 for r in pair]
        yield dict(task=t,block=b,contrast='H-'+other,mode=pair[0]['mode'],lim=pair[0]['lim'],
                   complete=complete,D=h-a,L=y-z,interaction=h-a-y+z,
                   crossover=complete and math.exp(a-h)<=0.95 and math.exp(y-z)<=0.95)

def sessions():
    for j in jobs():
        t,arm,v,b,cpu=j
        k=key(*j)
        n=nominations()[k]
        r=result(k)
        a=r['attempts']
        u=r['usage'] or {}
        rec=replay_data()[k][1:]
        checks=[q['check'] for q in n['attempts']]
        valid=[i for i,x in enumerate(a) if 'score' in x]
        eligible=[i for i in valid if a[i]['ok'] and a[i]['elapsed']<=LIMIT and n['attempts'][i]['activity']==v]
        early=[i for i in eligible if a[i]['elapsed']<=EARLY]
        wins=[i for i in eligible if n['baseline'] and a[i]['score']<=.95*n['baseline']]
        first=lambda ix:min((a[i]['elapsed'] for i in ix),default=None)
        yield dict(k=k,task=t,arm=arm,activity=v,block=b,cpu=cpu,attempts=len(a),evaluated=sum('obj' in x for x in a),
                   valid=len(valid),invalid=sum('obj' in x and 'score' not in x for x in a),eligible=len(eligible),early=len(early),
                   accepted=checks.count('accepted'),unknown=checks.count('unknown'),refuted=checks.count('refuted'),
                   checker_excluded=sum(checks[i] in ('unknown','refuted') for i in valid),
                   off_task=sum(c['activity'] not in (v,'') for c in n['attempts']),
                   distinct_src=len({x['source'] for x in rec}),distinct_graph=len({x['graph'] for x in rec if 'graph' in x}),
                   valid_graph=len({rec[i]['graph'] for i in valid}),eligible_graph=len({rec[i]['graph'] for i in eligible}),
                   intrinsics=sum(arm=='H' and 'arch::' in x['src'] for x in a),
                   strategies=' '.join(sorted({n['attempts'][i]['family'] for i in eligible})),
                   first_eligible=first(eligible),first_public_win=first(wins),elapsed=r['elapsed'],status=r['status'],
                   submission_seconds=sum(x['elapsed']-x['elapsedStart'] for x in a),
                   build_seconds=sum(x.get('built',0) for x in a),check_seconds=sum(x.get('checkWall',0) for x in a),
                   tokens_in=u.get('input_tokens'),cached=u.get('cached_input_tokens'),tokens_out=u.get('output_tokens'))

def diagnoses():
    for j in jobs():
        k=key(*j)
        a=result(k)['attempts']
        for i,rec in enumerate(replay_data()[k][1:]):
            z=rec.get('check')
            if not z or z['result']=='accepted':continue
            nexts=[x for x in a[i+1:] if 'obj' in x]
            good=[x for x,r in zip(a[i+1:],replay_data()[k][i+2:]) if r.get('check',{}).get('result')=='accepted']
            delta=lambda xs:xs[0]['elapsedStart']+xs[0]['built']-a[i]['elapsed'] if xs else None
            yield dict(k=k,attempt=i,status=z['result'],reason=z['reason'],valid='score' in a[i],
                       time=a[i]['elapsed'],next_build=delta(nexts),next_accepted_build=delta(good))

def binaries():
    for id,r in reserve_data().items():
        for p,g in r['placements'].items():
            ss=g.get('samples',[])
            yield dict(id=id,pad=g.get('override',p),entry=g['entry'],text=g['size'],instructions=g['n'],data=g['rodata'],
                       ops=' '.join(f'{o}={n}' for o,n in g['ops'].items()),external=' '.join(g['external']),
                       graph=g['graph'],bin=g['bin'],sibling=sum(s['sibling'] for s in ss),
                       classes=' '.join(str(round(median(vals),2)) for vals in zip(*(times(s['rows']) for s in ss))),
                       warm_ns=median(gm(times(s['rows'])) for s in ss) if ss else None,
                       first_ns=median(gm(row[1] for row in s['rows'][:4]) for s in ss) if ss else None)

def analyse():
    allrows=[]
    effects=[]
    for mode,lim in itertools.product(('live','enforce','empirical','narrow'),(EARLY,LIMIT)):
        rows=[outcome(j,mode,lim) for j in jobs()]
        effects.extend(contrasts(rows))
        allrows.extend(rows)
    for name,rows in [('sessions',sessions()),('deliveries',allrows),('contrasts',effects),
                      ('diagnoses',diagnoses()),('binaries',binaries())]:
        table(DATA/(name+'.csv'),map(roundall,rows))
if __name__=='__main__':analyse()
