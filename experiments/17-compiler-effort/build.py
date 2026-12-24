"""One physical path for each independent clean, warm and edit sequence."""
from sources import *
import re,shlex
PROFILES={'cheap':['opt-level=1'],'release':[],'thin':['lto="thin"'],'middle':['opt-level=2']}
MODES=['clean','warm','caller','inner']
def key(app,v,p):return f'{app}-{v}-{p}'
def dest(app,v,p,m,rep=0):return D/'builds'/f'{rep}-{key(app,v,p)}-{m}.json'
def binary(app,v,p,m):return W/'bin'/f'{key(app,v,p)}-{m}'
def cargo(app,p):
    cmd=['cargo','build','--locked','--offline','--release','--bin',NAMES[app],'-j8','-vv']
    if app=='grid':cmd+=['--features','recycle']
    for arg in PROFILES[p]:cmd+=['--config','profile.release.'+arg]
    return cmd
def run(app,v,p,rep):
    if all(dest(app,v,p,m,rep).exists() for m in MODES):return
    path=W/'build'
    if path.exists():shutil.rmtree(path)
    shutil.copytree(tree(app,v),path)
    target=W/'target'
    if target.exists():shutil.rmtree(target)
    cmd=cargo(app,p)
    assert shutil.disk_usage(W).free>4*2**30
    for m,idx in zip(MODES,[0,0,1,2]):
        if idx:edit(app,path,m)
        src=ident(path)
        assert src==load(D/'sources.json')[app]['states'][v][idx]
        log=W/'current.log'
        t=W/'time'
        before=time.time()
        with log.open('w') as f:
            start=time.monotonic_ns()
            ret=sp.run(['/usr/bin/time','-o',t,'-f','%U %S %M',*cmd,'--target-dir',target],
                 env=ENV,cwd=path,stdout=f,stderr=f)
            wall=time.monotonic_ns()-start
        s=log.read_text()
        assert ret.returncode==0,s[-1600:]
        crates=[]
        flags=None
        for line in s.splitlines():
            if 'rustc --crate-name ' not in line:continue
            args=shlex.split(line.split('rustc --crate-name ',1)[1].rstrip(chr(96)))
            crates.append(args[0])
            if args[0]==NAMES[app].replace('-','_') and 'bin' in args:
                flags=[args[j+1] for j,a in enumerate(args) if a=='-C']
        assert (not crates)==(m=='warm') and bool(flags)==(m!='warm'),(m,crates,s[-600:])
        u,k,rss=t.read_text().split()
        exe=target/'release'/NAMES[app]
        h=sha(exe)
        if rep==0 and m!='warm':shutil.copy2(exe,binary(app,v,p,m))
        same=h==sha(binary(app,v,p,'clean' if m=='warm' else m))
        save(dest(app,v,p,m,rep),dict(app=app,source=v,profile=p,trial=rep,mode=m,epoch=before,
             wall_ns=wall,cpu=float(u)+float(k),peak_kib=int(rss),units=crates,command=cmd,
             flags=flags,sha=h,matches_first=same,tree=src,size=exe.stat().st_size,
             text=int(sp.check_output(['size',exe]).splitlines()[-1].split()[0])))
        print(time.strftime('%T'),rep,app,v,p,m,round(wall/1e9,3),len(crates),same,flush=True)
def jobs(rep,apps,profiles):
    rng=random.Random(17010+rep)
    for app in apps:
        order=[(v,p) for v in 'OID' for p in profiles]
        rng.shuffle(order)
        for v,p in order:yield app,v,p,rep
if __name__=='__main__':
    (W/'bin').mkdir(exist_ok=True)
    for params in jobs(int(sys.argv[1]),sys.argv[2].split(','),sys.argv[3].split(',')):run(*params)
