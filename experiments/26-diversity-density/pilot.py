from common import *
import lab,tune
from concurrent.futures import ProcessPoolExecutor

def case(job):
    t,f,cpu=job
    os.sched_setaffinity(0,{cpu})
    d=WORK/'pilot'/t/f
    d.mkdir(exist_ok=True,parents=True)
    harness(d,t)
    src=(ROOT/t/(f+'.rs')).read_text()
    rows=[]
    for tag,text in [('seed',src),('8-true',dict(tune.variants(src))['8-true'])]:
        (d/'candidate.rs').write_text(text)
        b=lab.build(d,3,cpu)
        lab.execute(d,['./bench'],cpu)
        a=[lab.run(d,cpu,s,7,range(6)) for s in [17,19]]
        rows.append(dict(tag=tag,build=b,timing=a))
    print(t,f,[[round(lab.score(r)) for r in x['timing']] for x in rows],flush=True)
    return [t,f,rows]
if __name__=='__main__':
    jobs=[(t,f) for t in TASKS for f in FAMILIES[t]]
    with ProcessPoolExecutor(2) as p:
        rows=[]
        for j in range(0,len(jobs),2):
            rows+=list(p.map(case,[(t,f,i+2) for i,(t,f) in enumerate(jobs[j:j+2])]))
    write(DATA/'pilot.json.gz',rows)
