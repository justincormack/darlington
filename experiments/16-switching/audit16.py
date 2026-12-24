"""Audit published inputs, switching decisions, executable identities and tables."""
from score import *
def local():
    verify()
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        repo_root=Path(tmp)/'upstream'
        repo(repo_root)
        for i in STEPS:
            command(repo_root,'checkout','-q','-f','--detach',ORDER[i])
            for a in 'RM':
                if a=='M':command(repo_root,'apply','--index',str(PATCH))
                tree=confirm(repo_root,i,a)
                assert sha(binary(i,a))==load(record(i,a))['sha']
                for rep in range(N):
                    for r in load(D/'runs'/f'{rep}.json')['events']:
                        if r['step']==i and r.get('state')==a:assert r['git_tree']==tree
def audit():
    pilot=load(D/'pilot.json')
    orig=load(D.parent.parent/'15-conditional-evolution/data/builds/00-A-release.json')
    assert pilot['sha']==load(D/'discovery.json')['sha']==orig['sha']
    for key,p in pilot['classes'].items():
        assert len(p['rounds'])==10
        assert set(p['out'].values())=={load(D/'inputs.json')['train/'+key]['output']}
    rows=choose()
    assert rows==load(D/'schedule.json') and len(rows)==18 and sum(r['switch'] for r in rows)==9
    runs=[load(D/'runs'/f'{rep}.json') for rep in range(N)]
    for run in runs:
        direct=[r for r in run['events'] if r['policy']=='B']
        actions=[s for r in direct for s in r.get('actions',[])]
        assert all(sum(s.startswith(action) for s in actions)==4 for action in ['cherry-pick','revert','merge'])
        assert len(run['drill'])==4
        for k in ['B','C','L']:
            assert len([r for r in run['events'] if r['policy']==k and r['prepare']])==(5 if k=='C' else 4)
    t=load(D/'timings.json')
    assert len(t['cells'])==20 and len(load(D/'checks.json'))==15
    for i in STEPS:
        upstream=load(D.parent.parent/f'15-conditional-evolution/data/builds/{i:02}-A-release.json')
        assert load(record(i,'R'))['tree']==upstream['tree']
        for a in 'RM':
            x=load(record(i,a))
            assert x['upstream']==ORDER[i] and x['sha']==t['hashes'][f'{i}-{a}']
            assert x['gate']['counts']==[914 if i==30 else 912,0,0]
            assert x['gate']['fixtures']==load(record(i,'R'))['gate']['fixtures']
        checks=[r for r in load(D/'checks.json') if r['step']==i]
        assert len(set(r['error'] for r in checks))==len(set(r['output'] for r in checks))==1
        for r in checks:
            for k,pair in r['paths'].items():
                mapped=k in ['on','off_on'] or (k=='job' and r['mode']!='R')
                assert sum(pair)==5 and pair[0]==((5 if i==30 else 4) if mapped else 0)
    m=load(D/'mixed.json')
    assert m['hashes']=={a:load(record(15,a))['sha'] for a in 'RM'}
    assert len(m['rounds'])==10
    for rd in m['rounds']:
        assert sorted(rd['order'])==sorted(rd['ns'])==['F','M','R','job']
        for h in ['hold1','hold2']:
            assert [rd['keys'].count(h+'/'+k) for k in ['small','large']]==[2,8]
    if '--local' in sys.argv:local()
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)
        score(dest)
        tables=list(dest.glob('*.csv'))
        assert len(tables)==10
        for f in tables:assert f.read_bytes()==(D/f.name).read_bytes(),f.name
    print('5 releases, 10 builds, 18 epochs, 9 switches, 20 rejected stale deliveries. 10 tables agree.')
if __name__=='__main__':audit()
