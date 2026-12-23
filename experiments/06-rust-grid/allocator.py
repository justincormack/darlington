"""Sensitivity check on the same binary. Keep a normal-allocation baseline."""
import os
import subprocess
from bench import RUST,wire,random,run,defaultdict,median,SCOPES
from build import sha

def main():
    cases=[('4095','16','scan','8',c) for c in ['early','required','audit']]
    cases.append(('3073','11','mixed','2','audit'))
    jobs=[(k,setting) for k in cases for setting in ['default','2097152']]
    rng=random.Random(961)
    rows=[]
    times=defaultdict(list)
    checks={}
    for r in range(14):
        rng.shuffle(jobs)
        for k,setting in jobs:
            w,s,mode,q,caller=k
            env=os.environ.copy()
            assert 'MALLOC_MMAP_THRESHOLD_' not in env
            if setting!='default':
                env['MALLOC_MMAP_THRESHOLD_']=setting
            cmd=[RUST,'matched','direct',caller,w,q,'0','4']
            out=subprocess.check_output(cmd,input=wire(w,s,mode),env=env)
            v=list(map(int,out.split()))
            assert checks.setdefault(k,v[-1])==v[-1]
            rows.append([r,*k,setting,*v])
            for scope,x in zip(SCOPES,v):
                times[k,setting,scope].append(x/4)
    summary=[]
    for k in cases:
        for scope in SCOPES:
            a,b=[times[k,s,scope][5:] for s in ['2097152','default']]
            summary.append([*k,scope,median(b),median(a),*run.ratio(a,b)])
    print(sha(RUST))
    h='width stride mode queries caller '
    run.save('threshold','round '+h+'threshold '+' '.join(SCOPES)+' digest',rows)
    run.save('threshold-summary',h+'scope default_ns adjusted_ns ratio lo hi',summary)


if __name__=='__main__':
    main()
