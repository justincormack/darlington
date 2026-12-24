"""Upstream tests. Adapt network test addresses only in a private copy."""
from build13 import *

def test(a,src):
    d=W/('tests-'+a)
    if not d.exists(): cmd('git','clone','-q',W/'src',d)
    shutil.copytree(src/'src',d/'src',dirs_exist_ok=True)
    for file,changes in {
        'config/src/server.rs':[('0.0.0.0','127.0.0.1'),('12321','32992')],
        'config/src/admin.rs':[('9999','32993')],
        'server/segcache/tests/common.rs':[('12321','32992'),('9999','32993')]
    }.items():
        path=d/'src'/file
        s=path.read_text()
        for x,y in changes:
            assert x in s
            s=s.replace(x,y)
        path.write_text(s)
    args=['cargo','test','--offline','--locked','-j6']
    for package in ('session','protocol-memcache','entrystore','pelikan-segcache'):
        args+=['-p',package]
    args+=['--','--test-threads=1']
    path=W/('test-'+a+'.log')
    bound=set()
    with path.open('w') as log:
        p=sp.Popen(args,cwd=d,env=dict(ENV,CARGO_TARGET_DIR=str(W/('test-target-'+a))),stdout=log,stderr=log)
        while p.poll() is None:
            for line in cmd('ss','-Hntlp','sport = :32992 or sport = :32993').splitlines():
                bound.add(line.split()[3])
            time.sleep(.4)
    s=path.read_text()
    assert p.returncode==0,s[-1000:]
    assert bound=={'127.0.0.1:32992','127.0.0.1:32993'},bound
    counts=re.findall(r'test result: ok. (\d+) passed; (\d+) failed; (\d+) ignored',s)
    assert 'tests/integration.rs' in s and 'tests/integration_multi.rs' in s
    save('test-'+a,dict(args=args,bound=sorted(bound),integrations=[1,8],
        source=hashlib.sha256(sp.check_output(['git','diff','HEAD'],cwd=src)).hexdigest(),
        counts=[sum(map(int,c)) for c in zip(*counts)]))

if __name__=='__main__':
    for a in sys.argv[1:]:
        test(a,W/('src' if a=='A' else 'src-'+a))
