"""Verify assignment, archived identities and outcomes without executing submissions."""
from score import *

def check_archive(local):
    plan=load(D/'plan.json')
    assert plan==schedule()
    m=load(D/'packets.json')
    for t in tasks:
        b=m[t+'B']
        assert m[t+'S']==dict(b,**{'summary.md':sha(M/'summary.md')})
        assert m[t+'P']==dict(b,**{'Model.lean':sha(M/'Model.lean')})
        assert m[t+'SP']==m[t+'S']|m[t+'P']
        assert m[t+'R'].keys()==b.keys()|{'request.py'}
        assert m[t+'R']['request.py']==sha(M/'request.py')
        for f in b:
            if f!='ISSUE.md':assert m[t+'R'][f]==b[f]
        assert b['selection.rs']==digest(selection(t).encode())
        assert b['ISSUE.md']==sha(M/'ISSUE.md') and b['policy.rs']==sha(M/'policy.rs')
    for g in arms:
        a,b=m['covered'+g],m['relaxed'+g]
        assert {f for f in a if a[f]!=b[f]}=={'selection.rs'}
    assert load(D/"historical.json")["observations"]==load(D/"gates.json")["relaxed-ref"]
    pilots=[load(D/'pilot'/k/'result.json') for k in ['p1','p2']]
    assert all(r['sha']==sha(D/'pilot'/r['id']/'service.rs') for r in pilots)
    runs=list(sessions())
    assert len({r['thread'] for r in pilots+[r for r,d in runs]})==22
    assert max(r['launch']+r['elapsed']*1e9 for r,d in runs[:10])<=min(r['launch'] for r,d in runs[10:])
    drafts=load(D/'drafts.json')
    assert len(drafts)==sum(max(0,len(r['edits'])-1) for r,_ in runs)
    for r,d in runs:
        for j,(_,h) in enumerate(r['edits'][:-1],1):
            name=f"{r['id']}-draft{j}"
            x=drafts[name]
            assert x['source']==h and x['passed']==132
            assert x['obs']==load(D/'grades'/(r['id']+'.json'))['obs']
            if local:assert sha(W/'bin'/name)==x['sha']
        assert r['timeout'] or r['status']==0
        assert set(r['served'])<={'summary.md','Model.lean'}
        assert all(0<=dt<=r['elapsed'] for dt in r['served'].values())
        assert sha(d/'change.patch')==load(D/'grades'/(r['id']+'.json'))['patch']
        if local:
            integrate(r,d)
            grade_record=load(D/'grades'/(r['id']+'.json'))
            if 'sha' in grade_record:assert grade_record['sha']==sha(W/'bin'/r['id'])
    if local:
        from revisions import replay
        replay()
        assert signatures()==m
        for k,record in load(D/'controls.json').items():assert sha(W/'bin'/k)==record['sha']
        assert sp.check_output(['lean','material/Model.lean'],cwd=E)==(D/'proof.txt').read_bytes()
    with tempfile.TemporaryDirectory() as temp:
        out=Path(temp)
        score(out)
        for f in out.glob('*.csv'):assert f.read_bytes()==(D/f.name).read_bytes(),f
    print('22 fresh threads, 10 packet identities, 20 scored submissions and 40 timing blocks checked')
if __name__=='__main__':check_archive('--local' in sys.argv)
