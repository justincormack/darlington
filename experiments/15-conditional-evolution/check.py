from shared import *
import tempfile
def witness(exe):
    with tempfile.TemporaryDirectory(dir=W) as t:
        root=Path(t)
        (root/'src/.git/info').mkdir(parents=True)
        (root/'src/.git/info/exclude').write_text('local\n')
        (root/'src/local').write_text('hit\n')
        (root/'src/public').write_text('hit\n')
        out={}
        for flag in ['default','--no-require-git','--no-ignore-exclude','--no-ignore-vcs']:
            args=[] if flag=='default' else [flag]
            p=sp.run([exe,'--no-config','-j1','--sort','path',*args,'-l','hit','src'],env=ENV,cwd=root,capture_output=True)
            out[flag]=[p.returncode,p.stdout.decode(),p.stderr.decode()]
        return out
def validate(exe):
    w=witness(exe)
    for k,v in w.items():
        assert v==[0,('' if k in ('default','--no-require-git') else 'src/local\n')+'src/public\n',''],(k,v)
    return dict(witness=w,edges=fixtures.fixture(exe))
def query(exe,group,kind,check=False,extra=()):
    flags=[['-Fl','rare'],['--no-require-git','-c','hit'],['--no-ignore-exclude','-Fl','hit']][kind]
    start=time.perf_counter_ns()
    p=sp.run(['taskset','-c','4',*extra,*common.command(exe,flags)],cwd=W/group,env=ENV,
             stdout=sp.PIPE if check else sp.DEVNULL,stderr=sp.PIPE)
    cost=time.perf_counter_ns()-start
    assert p.returncode==0 and not p.stderr,(p.returncode,p.stderr[:300])
    if check:return [len(p.stdout),digest(p.stdout)]
    return cost

if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('Usage: python3 check.py path/to/rg')
    W.mkdir(parents=True,exist_ok=True)
    out=witness(Path(sys.argv[1]).resolve(strict=True))
    print(json.dumps(out,indent=2))
    for flag,v in out.items():
        lines=['src/public'] if flag in ['default','--no-require-git'] else ['src/local','src/public']
        if v!=[0,''.join(line+'\n' for line in lines),'']:
            sys.exit(f'Unexpected result for {flag}')
