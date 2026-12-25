"""Public tryout command in an isolated packet."""
from pathlib import Path
import subprocess as sp,json,time,os,statistics
d=Path('.')
env=dict(os.environ,LEAN_PATH='.')
def run(*a,stdin=''):
    p=sp.run(a,env=env,input=stdin,text=True,capture_output=True)
    if p.returncode:raise ValueError((p.stdout+p.stderr)[-1400:])
    return p.stdout
src=Path('Candidate.lean').read_text()
rec=dict(src=src,start=time.time())
try:
    Path('Solution.lean').write_text(src+'\n'+Path('wrapper').read_text())
    run('lean','-j1','-o','Solution.olean','-c','Solution.c','Solution.lean')
    run('leanc','-O3','Spec.c','Start.c','pad.c','Solution.c','driver.o','-o','bench')
    jobs=json.load(open('jobs'))
    lines=[(i,*j) for r in range(4) for j in jobs for i in [r%2,1-r%2]]
    out=run('./bench',stdin=''.join(' '.join(map(str,r))+'\n' for r in lines))
    rec['raw']=out
    for j in jobs:
        print(j,[round(statistics.median(int(y.split()[1])/j[-1] for x,y in zip(lines,out.splitlines()) if x==(i,*j))) for i in [0,1]])
    print(run('lean','-j1','Check.lean')[-200:])
    rec['proved']=True
except ValueError as e:
    print(e)
    rec['error']=str(e)
rec['end']=time.time()
with open('attempts','a') as f:print(json.dumps(rec),file=f)
