"""Separate targets for development checks. Never write to measured source trees."""
from build import *
def test(app,v,m):
    d=W/'test-src'
    if d.exists():shutil.rmtree(d)
    shutil.copytree(tree(app,v),d)
    if m=='inner':
        for k in ['caller','inner']:edit(app,d,k)
    h=ident(d)
    assert h==load(dest(app,v,'release',m))['tree']
    # A checkout can preserve earlier mtimes. Never carry local crates between trees.
    target=W/('test-'+app)
    if target.exists():shutil.rmtree(target)
    cmd=['cargo','test','--offline','--locked','-j8','--target-dir',target]
    if app=='rg':cmd+=['--workspace','--target','x86_64-unknown-linux-gnu']
    if app=='grid':cmd+=['--features','recycle','--lib']
    p=sp.run(cmd,cwd=d,env=ENV,capture_output=True)
    (W/f'{app}-tests.log').write_bytes(p.stderr+p.stdout)
    assert p.returncode==0,(app,p.stderr[-600:],p.stdout[-1200:])
    counts=re.findall(rb'test result: ok. (\d+) passed; (\d+) failed; (\d+) ignored',p.stdout)
    assert counts
    r=[sum(map(int,c)) for c in zip(*counts)]
    print(time.strftime('%T'),app,v,m,r,flush=True)
    return dict(app=app,v=v,mode=m,tree=h,counts=r)
if __name__=='__main__':
    # The Unicode tool has no tests of its own. Its file-level oracle runs per binary.
    save(D/'tests.json',[test(a,v,m) for a in ['grid','rg'] for v in 'OID' for m in ['clean','inner']])
