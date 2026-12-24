"""Cross-check original and edited trees, actual profiles and recomputed tables."""
from choose import *
from linked import linked
from sensitivity import sensitivity
from placement import analysis
def audit():
    with tempfile.TemporaryDirectory() as t:
        out=Path(t)
        profiles=decide(out)
        sensitivity(out,profiles)
        analysis(out,local="--local" in sys.argv)
        n=sum(len(ps) for ps in profiles.values())
        assert len(list((D/'builds').glob('*.json')))==36*n
        suites=load(D/'tests.json')
        assert len(suites)==12
        assert {(r['app'],r['v'],r['mode']) for r in suites}=={
            (a,v,m) for a in ['grid','rg'] for v in 'OID' for m in ['clean','inner']}
        for r in suites:
            assert r['tree']==load(dest(r['app'],r['v'],'release',r['mode']))['tree']
            assert r['counts'][0]>0 and r['counts'][1]==0
        for a in APPS:
            for tag,ps in [('main',BASIC),('bridge',profiles[a])]:
                if tag=='bridge' and len(ps)==3:continue
                checks=load(D/f'{tag}-{a}-check.json')
                assert len(checks['binaries'])==9*len(ps)
                truth=checks['truth']
                if tag=='bridge':assert truth==load(D/f'main-{a}-check.json')['truth']
                if a=='grid':
                    assert truth['extra']==17
                    for k,c in load(D/'inputs.json')['grid'].items():
                        # The CLI returns a wrapping sum of the per-stream digest.
                        assert truth[k]==(c['expect']*c['case'][-1])%(1<<64)
                if a=='unicode':assert truth['extra']['table']!=truth['ucd']['table']
                if a=='rg':
                    assert len(truth['extra'])==18
                    for k in load(D/'inputs.json')['rg']['queries']:
                        for copy in ['one','two']:
                            x=truth[copy+'-'+k]
                            assert x['status']==int(k=='miss') and bool(x['bytes'])==(k!='miss')
                for r in checks['binaries'].values():
                    assert bool(r['diagnostic'])==(a!='rg')
        if '--local' in sys.argv:
            from workloads import intact
            for app in APPS:
                intact(app)
                for v in 'OID':
                    # The build copies the archive, materialising directory symlinks
                    # such as ripgrep's HomebrewFormula. Hash that same file set.
                    src=out/app/v
                    shutil.copytree(tree(app,v),src)
                    for i,m in enumerate(STATES):
                        if i:edit(app,src,m)
                        assert ident(src)==load(D/'sources.json')[app]['states'][v][i]
                    for p in profiles[app]:
                        for m in STATES:assert sha(binary(app,v,p,m))==load(dest(app,v,p,m))['sha']
            linked(out,profiles)
        tables=sorted(out.glob('*.csv'))
        for f in tables:assert f.read_bytes()==(D/f.name).read_bytes(),f.name
        print(3*n,'configurations,',36*n,'Cargo invocations,',9*n,'timed builds,',len(tables),'tables agree')
if __name__=='__main__':audit()
