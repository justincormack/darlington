"""Separate reserve controls for the leading pilot alternatives."""
from evaluate import *
from generate import space


def pilots():
    for task,name in [('compact','gather-full'),('fifo','flat-mod-reverse')]:
        verified=task=='compact'
        table='library-builds.json' if verified else 'builds.json'
        record=next(v for v in json.loads((DATA/table).read_text())['builds']
                    if v['task']==task and v['name']==name)
        src=dict(family() if verified else space(task))[name]
        assert digest(src)==record['files']['Solution.lean']
        yield task,name,dict(src=src,sha=digest(src),proof=verified,files=record['files'],
                             ax=record.get('gate',{}).get('axioms'))


def collect():
    plan=json.loads((DATA/'study.json').read_text())
    controls=packed('placements')
    batches={}
    for task,k,a in pilots():
        record=check_one(k,1,a,task)
        builds=[record['linked']]+[link(path_for(k,1),task,p) for p in PADS[1:]]
        base=task+'-1'
        for p,b in zip(PADS,controls[base]['builds']):
            assert digest((OUT/base/('bench'+(str(p) if p else ''))).read_bytes())==b['bench']
        sym=max(builds[0]['symbols'],key=lambda n:builds[0]['symbols'][n]['size'])
        assert len({b['symbols'][sym]['start']%64 for b in builds})==4
        assert len({b['symbols'][sym]['size'] for b in builds})==1
        batches[k]=dict(task=task,record=record,builds=builds,rows=[])
        for p in PADS:execute(k+'-1',p,0,plan['sums'][task]['reserve']['0'])
    os.sched_setaffinity(0,{CPU})
    rng=random.Random(220562)
    jobs=[(k,p) for k in batches for p in PADS]
    for j,seed in enumerate(RESERVE):
        for k,p in rng.sample(jobs,len(jobs)):
            t=batches[k]['task']
            order=rng.sample([k+'-1',t+'-1'],2)
            before=sibling()
            ns={key:execute(key,p,seed,plan['sums'][t]['reserve'][str(seed)]) for key in order}
            batches[k]['rows'].append(dict(rep=j,pad=p,order=order,ns=ns,
                                       sibling=[b-a for a,b in zip(before,sibling())]))
    compress('known',batches)


def compare():
    batches=packed('known')
    for t,k,a in pilots():
        info=batches[k]
        assert info['record']['sha']==a['sha'] and info['record']['c']==a['files']['Solution.c']
        for p in PADS:
            rows=[r for r in info['rows'] if r['pad']==p]
            assert [r['rep'] for r in rows]==list(range(len(RESERVE)))
            ratios=[[x/y for x,y in zip(r['ns'][k+'-1'],r['ns'][t+'-1'],strict=True)] for r in rows[1:]]
            medians=[st.median(xs) for xs in zip(*ratios)]
            yield dict(task=t,name=k,verified=int(a['proof']),pad=p,ratio=st.geometric_mean(medians),
                       **{'c'+str(j):medians[j] if j<len(medians) else None for j in range(10)})


if __name__=='__main__':
    if '--check' not in sys.argv:collect()
    put('known',list(compare()),'--check' in sys.argv)
