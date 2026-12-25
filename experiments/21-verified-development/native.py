"""Compile each delivered implementation and exercise held-out queue traces."""
from common import *
import statistics as st
caps=[[1,8,32,128],[0,1,2,7,8,9],[3,15,17,31,33],[63,64,65,127,128,129]]
train=[[4,16,64],[0,1,4,5],[5,11,19],[23,24,25]]
def harness(stage,training=False):
    s=(E/'tickets/Measure.in').read_text()
    cs=train if training else caps
    val='match kind with\n'+''.join(f'    | {i if i!=3 else "_"} => #{v}\n' for i,v in enumerate(cs))
    call='target c xs'
    if stage=='drain':
        call='batched c (xs.map fun r => match r with | some _ => Group.one r | none => Group.drain ((seed+i)%11))'
    return s.replace('CAPS',val).replace('CALL',call)
def reference(stage):
    flag=str(stage in ('policy','merge','port','both')).lower()
    name={'blocks':f'blocked {flag}','merge':f'blocked {flag}','both':f'blocked {flag}',
          'mask':f'masked {flag}','port':f'masked {flag}'}.get(stage,f'fun c => flat {flag} c (wrap c)')
    body=(E/'control/Engine.lean').read_text()+f'\ndef target : QueueFn := {name}\n'
    if stage=='drain':body+='def batched c ops := target c (expand ops)\n'
    return body
def compile_one(k,stage,body):
    d=W/'native'/k
    d.mkdir(parents=True,exist_ok=True)
    setup(d,stage)
    (d/'Solution.lean').write_text(body)
    (d/'Main.lean').write_text('import Solution\n'+harness(stage))
    start=time.monotonic()
    for name in ['Spec','Solution','Main']:
        r=lean(d,'-o',name+'.olean','-c',name+'.c',name+'.lean')
        if r.returncode:raise ValueError(k,r.stdout[-800:])
    r=execin(d,['leanc','-O3','Spec.c','Solution.c','Main.c','-o','bench'])
    if r.returncode:raise ValueError(k,r.stdout[-800:])
    return dict(seconds=time.monotonic()-start,files=files(d),size=(d/'bench').stat().st_size)
def oracle(stage,seed,n,repeats):
    policy=stage in ('policy','merge','port','both')
    def mix(z,x):return (z*131+x+1)%1000000007
    sums=[]
    for kind,cs in enumerate(caps):
        z=0
        for i in range(repeats):
            c=cs[(i+seed)%len(cs)]
            q=[]
            for j in range(n):
                v=j*137+(seed+i)*17
                push=[j<150 or v%7<4,j%2==0,(j+seed+i)%41<14,j%257<128][kind]
                if push:
                    ok=len(q)<c or (policy and c>0)
                    x=q.pop(0)+1 if ok and len(q)==c else 0
                    if ok:q.append(v%43)
                    z=mix(mix(z,int(ok)),x)
                else:
                    for _ in range((seed+i)%11 if stage=='drain' else 1):
                        z=mix(mix(z,int(bool(q))),q.pop(0)+1 if q else 0)
            z=mix(z,991)
            for x in q:z=mix(z,x)
        sums.append(z)
    return sums
def run(k,seed,n,reps):
    args=[str(W/'native'/k/'bench'),str(seed),str(n),str(reps)]
    p=sp.run(args,timeout=12,capture_output=True,text=True)
    assert not p.returncode and not p.stderr,(k,p.stderr[:300])
    rows=[list(map(int,s.split())) for s in p.stdout.splitlines()]
    assert [i for i,_,_ in rows]==list(range(4))
    return [s for i,s,t in rows],[t for i,s,t in rows]
if __name__=='__main__':
    os.sched_setaffinity(0,{4})
    for stage in ['flat','blocks','mask','policy','merge','port','drain']:
        info=compile_one(stage,stage,reference(stage))
        sums,ns=run(stage,1929,512,36)
        assert sums==oracle(stage,1929,512,36)
        print(stage,ns,flush=True)
        save(D/'controls'/(stage+'.json'),dict(**info,ns=ns,sums=sums))
