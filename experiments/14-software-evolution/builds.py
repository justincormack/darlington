"""One stable path for every clean build, a persistent evolving tree per developer."""
from replay import *
import datetime,shlex
def stepfile(i):return D/'steps'/f'{i:02}.json'
def buildfile(i,a,mode):return D/'builds'/f'{i:02}-{a}-{mode}.json'
def binary(i,a,mode='release'):return W/'binaries'/f'{i:02}-{a}-{mode}'
def source(i,a,dest):
    step=load(stepfile(i))
    tree=W/'export'
    export(step['rev'],tree)
    if a!='A':
        apply(tree,sorted((E/'patches').glob('*.patch')))
    assert identity(files(tree))==step[a]['proposal'],(i,a)
    sync(tree,dest)
def busy():
    return [int(v) for v in Path('/proc/stat').read_text().splitlines()[0].split()[1:9]]
def hardware():
    return dict(time=datetime.datetime.now(datetime.UTC).isoformat(),load=os.getloadavg(),cpu=busy(),
                available=shutil.disk_usage(W).free)
def options(log):
    commands=[]
    for line in log.splitlines():
        if ' --crate-name ' not in line or 'rustc --crate-name' not in line:continue
        args=shlex.split(line.split('rustc --crate-name ',1)[1].rstrip(chr(96)))
        opts=[args[j+1] for j,arg in enumerate(args) if arg=='-C']
        commands.append((args[0],opts))
    return commands
def build(i,a,mode):
    dev=mode=='dev'
    dest=W/('inc-'+a if dev else 'clean')
    target=W/('target-'+a if dev else 'empty')
    if not dev and target.exists():shutil.rmtree(target)
    source(i,a,dest)
    before=hardware()
    assert before['available']>5*2**30
    logfile=W/'compile.log'
    flags=['cargo','build','--bin','rg','--offline','--locked','-j8','-vv','--target-dir',str(target)]
    env=ENV.copy()
    if dev:env['CARGO_INCREMENTAL']='1'
    else:flags.append('--release')
    t=W/'times'
    with logfile.open('w') as log:
        start=time.monotonic()
        p=sp.run(['/usr/bin/time','-o',t,'-f','%U %S %M',*flags],env=env,cwd=dest,stdout=log,stderr=log)
        elapsed=time.monotonic()-start
    after=hardware()
    log=logfile.read_text()
    assert p.returncode==0,log[-1300:]
    u,s,m=t.read_text().split()
    compiled=options(log)
    exe=target/('debug' if dev else 'release')/'rg'
    if not dev:
        assert len(compiled)>10 and any(n=='rg' for n,_ in compiled)
        shutil.copy2(exe,binary(i,a,mode))
    sections=run('size',exe).decode().splitlines()[-1].split()
    actual=[opts for crate,opts in compiled if crate=='rg']
    r=dict(step=i,arm=a,mode=mode,before=before,after=after,tree=load(stepfile(i))[a]['proposal'],
          sha=sha(exe),bytes=exe.stat().st_size,text=int(sections[0]),wall=round(elapsed,6),
          user=float(u),sys=float(s),rss_kib=int(m),crates=[n for n,_ in compiled],
          rustc=actual,command=flags,incremental=env.get('CARGO_INCREMENTAL'))
    # Only the compiler options and target paths are retained from verbose output.
    dump(buildfile(i,a,mode),json.loads(json.dumps(r).replace(str(W),'$W')))
    print('built',i,a,mode,round(elapsed,3),len(compiled),r['sha'][:10],time.strftime('%T'),flush=True)
def jobs():
    for i in range(51):
        for n,mode in enumerate(['dev','release']+(['repeat'] if i in [0,25,50] else [])):
            k=(i+n)%3
            for a in ('ABC'[k:]+'ABC'[:k]):yield i,a,mode
if __name__=='__main__':
    (W/'binaries').mkdir(exist_ok=True)
    for i,a,mode in jobs():
        f=buildfile(i,a,mode)
        if not f.exists():build(i,a,mode)
        else:
            r=load(f)
            assert r['tree']==load(stepfile(i))[a]['proposal']
            if mode!='dev':assert sha(binary(i,a,mode))==r['sha']
