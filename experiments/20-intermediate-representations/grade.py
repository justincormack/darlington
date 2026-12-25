"""Offline replay in a temporary workspace. Run on reviewed source only."""
from common import *
import gzip, re
def check(d,body,arm,initial):
    if hashes(d)!=initial:return dict(ok=False,reason='changed packet')
    if not body:return dict(ok=False,reason='empty submission')
    # Supplement command and source review. No imports outside the assigned packet and Std.
    if any(x not in modules(arm)+['Std'] for line in body.splitlines()
           if line.strip().startswith('import ') for x in line.split('--')[0].split()[1:]):
        return dict(ok=False,reason='unexpected import')
    (d/'Solution.lean').write_text(body)
    costs={}
    for step,args in [('build',['-o','Solution.olean','Solution.lean']),('check',['Check.lean'])]:
        if step=='check':shutil.copy(E/'Check.lean',d)
        t=time.monotonic()
        try:c=lean(d,*args)
        except sp.TimeoutExpired:return dict(ok=False,reason=step+' limit',costs=costs)
        costs[step]=time.monotonic()-t
        if step=='build':log=c.stdout
        if c.returncode or (step=='check' and not c.stdout.endswith('ACCEPT\n')):
            return dict(ok=False,reason=step,costs=costs,log=c.stdout)
    return dict(ok=True,costs=costs,log=log,axioms=c.stdout.splitlines()[0],
                edges=[json.loads(s[5:]) for s in c.stdout.splitlines() if s.startswith('EDGE ')])
def grade(k):
    r,x=observations(k)
    assert not r['changed']
    grades=[]
    with tempfile.TemporaryDirectory() as t:
        base=Path(t)
        packet(base,r['task'],r['arm'])
        assert hashes(base)==r['initial']
        for src in x['sources']:
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                shutil.copytree(base,d,dirs_exist_ok=True)
                grades.append(check(d,src,r['arm'],r['initial']))
    path=D/'runs'/k/'grades.json.gz'
    path.write_bytes(gzip.compress(json.dumps(grades,ensure_ascii=False).encode(),mtime=0))
    print(k,[int(g['ok']) for g in grades],flush=True)
def grades(k):
    return json.loads(gzip.decompress((D/'runs'/k/'grades.json.gz').read_bytes()))
if __name__=='__main__':
    import concurrent.futures
    ids=sys.argv[1:] or sorted(d.name for d in (D/'runs').iterdir())
    with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(grade,ids))
