"""Late diagnostic, no replacement for a primary or extension to its edit score."""
from cohorts import *
from analyse import shape
def build_extra():
    extra=anchors()
    for n in names:
        for rep in (2,3):
            key=n+'base'+str(rep)
            q=build(SRC/(key+'.'+ext[n[1]]),['R3'],record=False)
            cli.write(D/'replicas'/(key+'.json.gz'),q)
            extra+=keys(q)
    manifest('replicas',extra)
def score_extra():
    scores={q['key']:q for q in cli.records(ROOT/'replicas/results.csv')}
    rows=[]
    for f in sorted((D/'replicas').glob('*gz')):
        q=cli.read(f)
        (k,c),=q['cases'].items()
        z=dict(key=k,checked=0,structural=0,joint=0,verdict='build_failed')
        if 'links' in c:
            data=shape(c['links']['0'],k[0])
            structural=bool(data['edge'] and data['ops'] and not c['post']['aggregate'])
            z.update(checked=scores[k]['checked'],structural=int(structural),
                     joint=int(structural)*int(scores[k]['qualified']),verdict=scores[k]['verdict'])
        rows.append(z)
    cli.table(D/'replicas.csv',rows)
if __name__=='__main__':
    if 'build' in sys.argv:build_extra()
    else:score_extra()
