"""Check recorded execution identities, pair coverage, decisions and held-out population separation."""
from pathlib import Path
import sys,csv
from score import estimate
def rows(f):
    return list(csv.DictReader(f.open()))
ref=next(x.split()[0] for x in Path('data/host.txt').read_text().splitlines() if x.endswith(' reference'))
workers=rows(Path('workers/manifest.csv'))
noms={Path(r['patch']).stem for r in workers if r['tagged_delivery']=='1'}
assert len(noms)==4
allids={Path(r['patch']).stem for r in workers if r['patch']}
dev={r['hash'] for r in rows(Path('workers/development.csv')) if r['arm']=='1'}
assert len(allids)==12
for phase in sys.argv[1:]:
    folder=Path('data')/phase
    seed,histories,expected={'evaluation':('137093',['32591','47521'],allids),
                             'confirmation':('820763',['70117','88069'],noms)}[phase]
    activity=rows(folder/'activity.csv')
    for ident in expected:
        for h in histories:
            block=[r for r in activity if r['id']==ident+'_'+h]
            last=max(int(r['attempt']) for r in block)
            samples=[r for r in block if int(r['attempt'])==last and r['stage']=='run']
            assert samples and all(int(r['compilers'])==0 and float(r['sibling_busy'])<.25 for r in samples)
    scores=rows(folder/'scores.csv')
    assert {r['id'] for r in scores}==expected
    passing=[]
    for result in scores:
        name=result['id']
        binary=(folder/f'{name}.sha256').read_text().strip()
        assert binary in dev, ('development image mismatch',name)
        assert binary==(Path('data/evaluation')/f'{name}.sha256').read_text().strip()
        files=[folder/f'{name}_{h}.csv' for h in histories]
        for hist,path in zip(histories,files):
            events=rows(path)
            assert len(events)==804
            assert all(r['seed']==seed and r['history']==hist and r['hash']==(ref if r['arm']=='0' else binary) for r in events)
            assert sum(r['phase']=='recovered' for r in events)==4
            assert sum(r['phase']=='idle' for r in events)==128
            assert sum(r['phase']=='done' for r in events)==64
        values,_=estimate(files,7)
        assert values[-1]==result['decision'] and round(values[0],6)==float(result['cost'])
        if result['decision']=='pass' and name in noms:passing.append((values[0],name))
    print(phase,'verified',len(expected),'images,',len(expected)*112,'timed traces')
    if phase=='evaluation':
        print('provisional',min(passing) if passing else 'reference')
    else:
        fixed=Path('provisional.txt').read_text().strip()
        print('accept',fixed if fixed in {n for _,n in passing} else 'reference')
