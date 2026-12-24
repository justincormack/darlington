"""Reconstruct the tables from records. --local also checks the source and delivery archive."""
from diagnostics import *
from exposure import exposure
from preventive import precise
from carry15 import carry
from layout15 import address,compare
def check_policy(root,r,a,version,key,src):
    install(root,a,version)
    shutil.copy(current(a,version),root/'policy.py')
    sync(src,root/'ship')
    observed=json.loads(run(sys.executable,'policy.py',cwd=root))
    assert observed==r[a][key],(r['step'],a,version,key)

def verify_local():
    for name,item in load(D/'inputs.json').items():
        assert identity(files(W/name))==item['hash']
    for i,rev in enumerate(manifest()):
        r=load(file(i))
        assert r['rev']==rev
        if i:
            assert git('rev-parse',rev+'^1').decode().strip()==r['prev']
            assert digest(git('diff','--binary',r['prev'],rev))==r['delta']
            assert git('diff','--name-only',r['prev'],rev).decode().splitlines()==r['paths']
        info=dict(step=i,paths=r['paths'],message=git('show','-s','--format=%B',rev).decode())
        assert r['input']==digest(json.dumps(info,sort_keys=True).encode())
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)/'src'
            for a in ['A','B','C','stale']:
                export(rev,d)
                assert sha(d/'Cargo.lock')==r['lock']
                edit=selected(a,i)
                if a=='A':sync(d,Path(t)/'upstream')
                if edit:apply(d,[edit])
                assert identity(files(d))==r[a]['proposal']
                if a in 'BC':
                    if i==15:
                        check_policy(Path(t),r,a,i,'recheck',d)
                        export(rev,d)
                        apply(d,[selected(a,i-1)])
                    assert identity(files(d))==r[a]['merged']
                    check_policy(Path(t),r,a,i-1,'decision',d)
            if i in [0,14,15,30]:
                export(rev,d)
                precise(d)
                assert identity(files(d))==load(D/f'prevent-{i:02}.json')['tree']
    assert [compare(i) for i in range(31)]==load(D/'sections.json')
    for i,a,mode in jobs():
        if mode!='dev':assert sha(binary(i,a,mode))==load(buildfile(i,a,mode))['sha']
    for i in [0,14,15,30]:
        assert sha(binary(i,'P'))==load(D/f'prevent-{i:02}.json')['sha']
    for i in [0,15,30]:
        for a,meta in load(D/f'offsets-{i:02}.json').items():
            assert sha(binary(i,a))==meta['sha'] and address(binary(i,a))==meta['addr']
def audit():
    assert (D/'order.txt').read_text().splitlines()==[r['rev'] for r in records()]
    dev=load(D/'dev.json')
    for k in ['truth','checks']:assert dev['original'][k]==dev['skip'][k]
    ratios=[sum(r['times']['skip'][:2])/sum(r['times']['original'][:2]) for r in dev['rounds']]
    assert len(ratios)==9 and st.median(ratios)<=.99 and sum(x<1 for x in ratios)>=7
    if '--local' in sys.argv:verify_local()
    with tempfile.TemporaryDirectory() as t:
        out=Path(t)
        ledger15(out)
        if '--history' not in sys.argv:
            assert len(list((D/'builds').glob('*.json')))==195
            witness15=load(D/'release-witness.json')
            step=load(file(15))
            for a in ['A','B','C','stale']:
                item=witness15[a]
                assert item['tree']==step[a]['proposal']
                assert item['witness']==step['tests'][item['tree']]['witness']
                if a!='stale':assert item['sha']==load(buildfile(15,a,'release'))['sha']
                if '--local' in sys.argv:
                    assert sha(binary(15,a))==item['sha'] and witness(binary(15,a))==item['witness']
            history=list(csv.DictReader((D/'carry.csv').open()))
            assert [r['rev'] for r in history]==[r['rev'] for r in records()[1:]]
            assert all((r['conflicts'],r['same'])==(('1','0') if i==15 else ('0','1'))
                       for i,r in enumerate(history,1))
            if '--local' in sys.argv:carry(out)
            main(out)
            exposure(out)
            extra(out)
            for i in [0,14,15,30]:
                step=load(file(i))
                ref=step['tests'][step['A']['proposal']]
                control=load(D/f'prevent-{i:02}.json')
                for k in ['counts','fixtures']:assert control['gate'][k]==ref[k]
                calls=control['statx']
                assert calls['B']==calls['C']==calls['P']
                assert calls['A'][2]==calls['B'][2]
                assert (calls['A'][1]==calls['B'][1])==(i>=15)
                assert calls['A'][0]>calls['B'][0]
            for i in [0,15,30]:
                info=load(D/f'offsets-{i:02}.json')
                assert all(info[a]['sha']==load(buildfile(i,a,'release'))['sha'] for a in 'AB')
        tables=sorted(out.glob('*.csv'))
        for f in tables:assert f.read_bytes()==(D/f.name).read_bytes(),f.name
        print(f'31 states, 93 deliveries, 16 invalid stale proposals. {len(tables)} tables agree.')
if __name__=='__main__':audit()
