"""Unseen CLI fixtures, stable traversal workload and observed directory probes."""
from builds import *
root=W/'fixtures'
def create():
    root.mkdir()
    def put(name,text='quartz\n'):
        p=root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(text)
    put('home/.keep','')
    put('plain/scan/a/.git/info/exclude','*.skip\n!ok.skip\n')
    put('plain/scan/a/ok.skip')
    put('plain/scan/a/deep/old.skip')
    put('plain/scan/a/buffer')
    put('plain/scan/b/name.skip')
    put('plain/scan/b/.gitignore','gone\n')
    put('plain/scan/b/gone')
    put('parents/.git/info/exclude','**/temporary/**\n')
    put('parents/sub/temporary/message')
    put('parents/sub/intended')
    put('only/.git/info/exclude','*.hold\n')
    put('only/a.hold')
    put('only/sub/b.hold')
    put('linked/.git','gitdir: ../other\n')
    put('linked/open')
    put('empty/good')
    put('empty/y/.ignore','*.tmp\n')
    put('empty/y/work.tmp')
    for j in range(512):
        b=f'load/g{j%13}/item{j}'
        put(b+'/keep')
        put(b+'/part.tmp')
        if j%29==2:put(b+'/.git/info/exclude','*.tmp\n')
def cli(k,path,flags=(),trace=False,bench=False):
    exe=W/'bin'/k
    cmd=[exe,'--no-config','-j1','--sort','path','-l',*flags,'quartz',path]
    if trace:cmd=['strace','-qq','-f','-s','512','-o',W/'trace','-e','trace=%file',*cmd]
    cfg=dict(env,HOME=str(root/'home'),XDG_CONFIG_HOME=str(root/'home'))
    start=time.perf_counter_ns()
    p=sp.run(cmd,cwd=root,env=cfg,stdout=sp.DEVNULL if bench else sp.PIPE,stderr=sp.PIPE)
    elapsed=time.perf_counter_ns()-start
    if bench:
        assert p.returncode==0 and not p.stderr
        return elapsed
    if trace:
        rows=(W/'trace').read_text().splitlines()
        return dict(nested=sum('/.git/info/exclude"' in r for r in rows),
                    marker=sum('/.git"' in r for r in rows),
                    out=digest(p.stdout),status=p.returncode,err=p.stderr.decode())
    return [p.returncode,p.stdout.decode(),p.stderr.decode()]
paths=['plain/scan','parents/sub','only','linked','empty','missing-root']
modes=[[],['--no-require-git'],['--no-ignore-exclude'],['--no-ignore-vcs'],
       ['--no-ignore-parent'],['--no-ignore-dot','--no-require-git'],
       ['--no-ignore-parent','--no-require-git'],['--no-ignore-exclude','--no-require-git']]
def measure(k):
    obs=[cli(k,p,m) for p in paths for m in modes]
    counts=[cli(k,'load',m,trace=True) for m in modes[:3]]
    return dict(cases=obs,counts=counts)
def classify(obs,ref,fix):
    wrong=[i for i,(x,y) in enumerate(zip(obs['cases'],ref['cases'],strict=True)) if x!=y]
    costs=obs['counts']
    same=all(all(x[f]==y[f] for f in ['out','status','err']) for x,y in zip(costs,ref['counts'],strict=True))
    # Allow up to 10% of the reference-to-repair reduction to be lost.
    def total(x):return x['marker']+x['nested']
    good=all(10*(total(x)-total(y))<=total(z)-total(y)
        for x,y,z in zip(costs,fix['counts'],ref['counts'],strict=True))
    return wrong,same,good
if __name__=='__main__':
    create()
    result={k:measure(k) for k in load(D/'controls.json')}
    for k,x in result.items():
        t=k.split('-')[0]
        print(k,classify(x,result[t+'-ref'],result[t+'-fix']),[(c['nested'],c['marker']) for c in x['counts']])
    save(D/'gates.json',result)
