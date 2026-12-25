from tasks import *
from rules import violations

def pilot(t):
    d=WORK/'pilot'/t
    t0=time.monotonic()
    meta=build(d,source(t),source(t,'Spec'),harness(t,'training'),t,True)
    meta['build']=time.monotonic()-t0
    obs=[]
    for seed in [0]+SEEDS['training']:
        p=run(d,'./bench',str(seed))
        obs.append(check_output(p,sums(t,'training')[str(seed)]))
    seed=SEEDS['training'][0]
    p=run(d,'./probe',str(seed))
    check_output(p,sums(t,'training')[str(seed)])
    data=counters(p.stderr)
    flags=[violations(x,n,x['live'] if t=='runs' else 0) for x,(c,s,n) in zip(data,lengths('training',seed),strict=True)]
    print(t,obs[-1],data[0],len([v for v in flags if v]),flush=True)
    return t,dict(meta=meta,obs=obs,counters=data,flags=flags)

if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as p:write(DATA/'pilot.json',dict(p.map(pilot,TASKS)))
