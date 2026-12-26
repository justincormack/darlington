"""Retrospective comparison only. Slower placement relative to same-pad control."""
from kit import *

def rankings():
    times=cli.records(R/'corpus/data/timings.csv')
    cohorts=cli.records(D/'curves.csv')
    for task in ['pair','scan']:
        for run in ['native','repeat']:
            classes={}
            for q in times:
                if (q['task'],q['run'])==(task,run):
                    classes.setdefault(q['workload'],{})[q['key']]=float(q['slower_placement_ratio'])
            classes['max']={k:max(v[k] for v in classes.values()) for k in next(iter(classes.values()))}
            for stage in ['public','first','third','fourth','last','scan']:
                if task=='scan' and stage!='scan':continue
                group=[r for r in cohorts if r['stage']==stage]
                if task=='pair' and stage=='scan':continue
                options={'tested':set(classes['max']),'common':set(group[0]['replayed'].split())}
                for who in 'IRV':
                    options[who]=set.intersection(*(set(c['route_groups'].split()) for c in group if c['author'][0]==who))
                if stage in ['last','scan']:
                    options['manual-union']=set.union(options['I'],options['R'])
                    options['after-planes']=options['manual-union']|{'P2','P4'}
                    options['complete-at-cap']={'R1'}
                for name,s in options.items():
                    for cls,cost in classes.items():
                        winner=min(s & cost.keys(),key=cost.get,default=None)
                        yield dict(task=task,run=run,stage=stage,policy=name,workload=cls,winner=winner,
                                   ratio=round(cost[winner],4) if winner else None)
if __name__=='__main__':cli.table(D/'selection.csv',rankings())
