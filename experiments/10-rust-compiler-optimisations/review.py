"""Analyse matched edits and check a few pinned-code predictions."""
from collections import defaultdict
from statistics import mean, median
from matrix import DATA, bench, csv, sys
from measure import jobs, groups, names


def read(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def check():
    # Do not infer loss of packed addition when it moved into a helper.
    sites=defaultdict(list)
    for path in sorted(DATA.glob('*-signals.csv')):
        for r in read(path.stem):
            sites[r['label']].append(r)
    for label,expected in [('base-3',True),('base-novec',False),('base-s',False),
                           ('lanes-novec',True),('lanes-both',False),('pairs-both',True),
                           ('share-3',True),('baseEdit-3',True),('shareEdit-3',True)]:
        functions=[r for r in sites[label] if r['part'] in ['rect','words']]
        assert functions and all(int(r['asm']) for r in functions)
        assert any(int(r['paddq']) for r in functions)==expected,label
    for v in ['checked','assume']:
        helpers=[r for r in sites[v+'-3'] if r['part']=='helper']
        assert len(helpers)==2 and all(int(r['ir']) for r in helpers)
        assert any(int(r['bounds']) for r in helpers)==(v=='checked')
    print('Pinned reduction and bounds signals passed')


def compare(stage):
    # Compare edited variants against the edited original, then against
    # their own previous implementation. Report fresh losses separately.
    raw=read(stage)
    rows=[]
    for p,vs in groups[stage].items():
        for mode in ['all',*sorted({k[3] for k in jobs[stage]})]:
            times=defaultdict(lambda:defaultdict(list))
            for r in raw:
                if int(r['round'])<5 or mode not in ['all',r['mode']]:
                    continue
                times[r['label']][r['round']].append(int(r['total'])/int(r['reps']))
            def series(v):
                return [mean(times[v+'-'+p][str(i)]) for i in range(5,14)]
            for v in vs:
                refs=['base']
                if v.endswith('Edit'):
                    refs=['baseEdit',v.removesuffix('Edit')]
                for control in refs:
                    rows.append([p,mode,v,control,*[round(x,4) for x in
                                 bench.run.ratio(series(v),series(control))]])
    bench.run.save(stage+'-paired','profile mode source control ratio lo hi',rows)
    if stage=='fresh':
        losses=defaultdict(list)
        for r in read('fresh-cells'):
            losses[r['label']].append(float(r['total_ratio']))
        results=[]
        for label,x in losses.items():
            assert len(x)==27
            results.append([label,min(x),max(x),sum(t>1 for t in x),sum(t>1.05 for t in x)])
        bench.run.save('fresh-losses','label best worst slower over5',results)


if __name__=='__main__':
    check()
    compare(sys.argv[1])
