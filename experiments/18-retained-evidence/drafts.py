"""Post hoc comparison of hash-matched intermediate versions. Never execute command text."""
from evaluate import *
import shlex,re

def recover(x):
    found={}
    for cmd,code in x['commands']:
        if code!=0 or 'update.rs' not in cmd:continue
        raw=shlex.split(cmd)[-1]
        for m in re.finditer(r"cat\s*>\s*update\.rs\s*<<\s*'?(\w+)'?[^\n]*\n(.*?)^\1$",raw,re.M|re.S):
            s=m[2]
            found[hashlib.sha256(s.encode()).hexdigest()]=s
    return found

def drafts():
    os.sched_setaffinity(0,{4})
    rng=random.Random(1809)
    out=[]
    for x,d in sessions():
        if len(x['edits'])<2:continue
        k=x['id']
        t=x['task']
        found=recover(x)
        for j,(elapsed,h) in enumerate(x['edits'][:-1]):
            assert h in found,(k,h)
            old=k+'-draft'+str(j)
            meta=build(t,old,found[h])
            record=dict(id=k,index=j,time=elapsed,meta=meta,observations=[])
            out.append(record)
            if not meta['ok']:continue
            for g,job in enumerate(jobs[t]):
                for r in range(10):
                    order=rng.sample([old,k],2)
                    pair=[list(map(int,sp.check_output([W/'bench'/t/name/'run',*map(str,job)]).split())) for name in order]
                    assert pair[0][1]==pair[1][1]
                    record['observations'].append(dict(geometry=g,round=r,order=order,
                        final=pair[order.index(k)][0],draft=pair[order.index(old)][0],digest=pair[0][1]))
    save(D/'drafts.json',out)
if __name__=='__main__':drafts()
