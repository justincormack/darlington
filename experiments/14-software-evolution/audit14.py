"""Read-only verification of the published tables. --local checks the original archives too."""
from score import *
from compile_summary import summarize
from placement import summarize_layout
from offset import summarize_offsets
from builds import binary,order,export,files,apply,identity,git
import tempfile
def history(local):
    rows=steps()
    hs=(D/'order.txt').read_text().splitlines()
    assert len(set(hs))==51 and hs==[r['rev'] for r in rows]
    assert all(r['B']['proposal']==r['C']['proposal']!=r['A']['proposal'] for r in rows)
    fixture=load(D/'fixtures.json')
    assert len(fixture['o'])==13 and all(v==fixture['o'] for v in fixture.values())
    for name in ['discovery','both']:
        m=load(D/f'dev-{name}.json')
        for a,h in m['hashes'].items():
            assert h==load(D/f'test-{a}.json')['sha']
            assert m['checks'][a]==m['checks']['o']
            if a=='o':continue
            for b in (['o','exclude'] if a=='pool-exclude' else ['o']):
                q=[sum(row[a])/sum(row[b]) for row in m['times']]
                assert len(q)==9 and st.median(q)<=.99 and sum(v<1 for v in q)>=7
    if not local:return
    assert hs==order()
    for k,h in load(D/'partitions.json').items():
        assert sha(W/(k+'.json'))==h
        assert all(sha(W/k/f)==v for f,v in load(W/(k+'.json'))['files'].items())
    with tempfile.TemporaryDirectory() as tmp:
        for i,r in enumerate(rows):
            h=r['rev']
            d=Path(tmp)/'source'
            if i:
                assert git('rev-parse',h+'^1').decode().strip()==hs[i-1]
                assert digest(git('diff','--binary',hs[i-1],h))==r['delta']
            info=dict(step=i,paths=r['paths'],message=git('show','-s','--format=%B',h).decode())
            assert digest(json.dumps(info,sort_keys=True).encode())==r['input']
            export(h,d)
            assert identity(files(d))==r['A']['proposal']
            apply(d,sorted((E/'patches').glob('*.patch')))
            assert identity(files(d))==r['C']['proposal']
def check(local):
    history(local)
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)
        ledger(out)
        if '--history' not in sys.argv:
            assert len(list((D/'builds').glob('*.json')))==315
            for i,a,mode in jobs():
                b=load(buildfile(i,a,mode))
                if local and mode!='dev':assert sha(binary(i,a,mode))==b['sha']
                if mode=='repeat':assert b['sha']==load(buildfile(i,a,'release'))['sha']
            for i in range(51):
                assert load(buildfile(i,'B','release'))['sha']==load(buildfile(i,'C','release'))['sha']
            for i in [0,25,50]:
                meta=load(D/f'links-{i:02}.json')
                for arm,item in meta.items():
                    if local:assert sha(binary(i,arm))==item['sha']
                    if arm in 'AB':assert item['sha']==load(buildfile(i,arm,'release'))['sha']
            summarize_layout(out)
            summarize_offsets(out,local)
            model(out)
            summarize(out)
            semantics=load(D/'semantics.json')
            assert [(i,a) for i,a,_ in semantics]==[(i,a) for i in range(51) for a in 'ABC']
            for i,a,s in semantics:
                assert s==semantics[3*i][2]
        for f in sorted(out.glob('*.csv')):
            assert f.read_bytes()==(D/f.name).read_bytes(),f
        print('51 states, 153 deliveries, 204 decisions.',len(list(out.glob('*.csv'))),'tables agree.')
if __name__=='__main__':check('--local' in sys.argv)
