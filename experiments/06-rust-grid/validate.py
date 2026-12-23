"""Recheck saved service batches and score the preselected idiomatic policy."""
from bench import DATA,KEY,SCOPES,jobs,run,verify,defaultdict,mean,median


def check(stage):
    names=['lean','matched']
    if stage!='matched':
        names.extend(['native','seen','idiomatic'])
    times=defaultdict(list)
    with (DATA/f'{stage}.csv').open() as f:
        for d in run.csv.DictReader(f):
            key=tuple(d[k] for k in KEY.split())
            _,caller,w,s,mode,q,x=key
            t=times[key,d['variant']]
            assert int(d['round'])==len(t)
            n=int(d['reps'])
            digest=verify.reference(int(w),int(s),mode,int(q),int(x),caller=='audit')
            assert int(d['digest'])==(digest*n)&verify.MAX
            assert sum(int(d[k]) for k in SCOPES[1:])<=int(d['total'])
            t.append(int(d['total'])/n)
    assert set(times)=={(k,name) for k in jobs(stage) for name in names}
    assert all(len(v)==14 for v in times.values())
    print(stage,len(times)*14,'batches passed')
    return {k:v[5:] for k,v in times.items()}


def score(times):
    groups=defaultdict(list)
    for key in jobs('fresh'):
        groups[key[0],key[1],key[4]].append(key)
    rows=[]
    for group,keys in sorted(groups.items()):
        # Use the same producer contract for every alternative, including checkpoints.
        costs={v:mean(median(times[k,v]) for k in keys) for v in ['idiomatic','seen','native']}
        best=min(costs,key=costs.get)
        def mix(v):
            return [mean(x) for x in zip(*(times[k,v] for k in keys),strict=True)]
        rows.append([*group,best,costs[best],costs['idiomatic'],costs['idiomatic']-costs[best],
                     *run.ratio(mix('idiomatic'),mix(best))])
    run.save('scores','source caller reports best best_ns owned_ns excess_ns ratio lo hi',rows)


def schedules(times):
    rows=[]
    for k in jobs('idiomatic'):
        if k[4]!='distinct':
            continue
        scan=(*k[:4],'scan',*k[5:])
        for v in ['lean','matched','idiomatic']:
            a,b=times[scan,v],times[k,v]
            rows.append([*k[:4],v,median(a),median(b),*run.ratio(a,b)])
    run.save('schedules','source caller width stride variant scan_ns distinct_ns ratio lo hi',rows)


if __name__=='__main__':
    check('matched')
    schedules(check('idiomatic'))
    score(check('fresh'))
