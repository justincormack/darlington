"""Balanced cells. Within a round each program runs on the identical job."""
from workloads import *
def sibling():
    return list(map(int,next(x for x in Path('/proc/stat').read_text().splitlines() if x.startswith('cpu12 ')).split()[1:9]))
def quiet():
    for _ in range(180):
        if float(Path('/proc/pressure/cpu').read_text().split()[1].split('=')[1])<2:return
        time.sleep(1)
    raise RuntimeError('CPU contention')
def sample(app,profiles,tag):
    os.sched_setaffinity(0,{4})
    checks=load(D/f'{tag}-{app}-check.json')['binaries']
    intact(app)
    rng=random.Random(170+APPS.index(app))
    manifest={}
    for mode in STATES:
        for k,exe in variants_for(app,mode,profiles).items():
            h=sha(exe)
            assert h==checks[mode+'-'+k]['sha']
            manifest[mode+'-'+k]=h
    quiet()
    rows=[]
    for j in range(10):
        jobs=[(mode,k) for k in cases(app) for mode in STATES]
        for mode,k in rng.sample(jobs,len(jobs)):
            exes=variants_for(app,mode,profiles)
            order=rng.sample(list(exes),len(exes))
            t=sibling()
            ns={label:invoke(app,exes[label],k) for label in order}
            rows.append(dict(mode=mode,case=k,round=j,order=order,ns=ns,sibling=[x-y for x,y in zip(sibling(),t)]))
        print(time.strftime('%T'),app,'round',j,flush=True)
    save(D/f'{tag}-{app}-timing.json',dict(sha=manifest,observations=rows))
    intact(app)
if __name__=='__main__':
    for app in sys.argv[1:]:sample(app,BASIC,'main')
