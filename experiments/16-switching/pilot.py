from corpus import *
import subprocess as sp, time,statistics as st
BASE=['--no-config','--no-ignore','--sort','path','--color','never','-j1','-a','-F','-c']
def search(exe,flag,key,check=False):
    flags={'auto':[],'map':['--mmap'],'read':['--no-mmap']}[flag]
    start=time.perf_counter_ns()
    p=sp.run(['taskset','-c','4',exe,*BASE,*flags,'MARKER','src'],cwd=W/key,stderr=sp.PIPE,
             stdout=sp.PIPE if check else sp.DEVNULL)
    t=time.perf_counter_ns()-start
    assert not p.returncode and not p.stderr,p.stderr
    if check:
        got=digest(p.stdout)
        assert got==load(D/'inputs.json')[key]['output'],(got,p.stdout[:100])
        return got
    return t
def pilot(exe):
    rng=random.Random(161)
    results={}
    for k in ['small','large']:
        key='train/'+k
        arms=['auto','map','read']
        out={a:search(exe,a,key,True) for a in arms}
        rounds=[{a:search(exe,a,key) for a in rng.sample(arms,3)} for _ in range(10)]
        r=[rd['map']/rd['auto'] for rd in rounds[1:]]
        print(k,st.median(r),sum(x<1 for x in r),[round(st.median(rd[a] for rd in rounds[1:])/1e6,2) for a in arms])
        results[k]=dict(out=out,rounds=rounds)
    dump(D/'pilot.json',dict(sha=sha(exe),classes=results))
if __name__=='__main__':
    if os.environ.get('DISCOVERY'):
        BASE.remove('-a')
    pilot(W/'pilot')
