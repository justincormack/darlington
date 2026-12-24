"""Replay reviewed diffs and run the same consumer, output and cost checks."""
from gates import *
import sys
def sessions():
    for block in load(D/'plan.json'):
        for job in block:
            d=D/'sessions'/job['id']
            r=load(d/'result.json')
            assert all(r[k]==v for k,v in job.items())
            yield r,d

def integrate(r,d):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'dir.rs'
        path.write_text(shortcut(get('dir.rs')))
        assert sha(path)==r['initial']
        patch=(d/'change.patch').read_bytes()
        if patch:
            sp.run(['patch','--batch','--silent','--fuzz=0',path],cwd=tmp,input=patch,check=True)
        assert sha(path)==r['sha'],r['id']
        return path.read_text()

def tidy():
    # An empty context line has no diff marker in Git's blank-line form.
    for r,d in sessions():
        patch=d/'change.patch'
        patch.write_text(''.join('\n' if line==' \n' else line for line in patch.read_text().splitlines(True)))
        integrate(r,d)

def grade():
    expected=load(D/'controls.json')
    for k,v in expected.items():assert v['sha']==sha(W/'bin'/k)
    for r,d in sessions():
        t,k=r['task'],r['id']
        result=D/'grades'/(k+'.json')
        if result.exists():continue
        s=integrate(r,d)
        baseline=get('dir.rs')
        # Spot check for edits outside the requested production code.
        assert s.split('#[cfg(test)]\nmod tests')[-1]==baseline.split('#[cfg(test)]\nmod tests')[-1]
        m=build(t,k,s)
        m["patch"]=sha(d/"change.patch")
        # Structural check to supplement manual review of argument order and data flow.
        body=s.split('#[cfg(test)]\nmod tests')[0]
        m['integrated']=all(re.search(pattern,body) for pattern in [
            r'Queries\s*::\s*new', r'\.parent\(\s*parent\s*\)',r'\.child\(\s*dir\s*\)'])
        m['integrated'] &= not any(expr in body for expr in [
            'parent.join(".git").exists()', 'dir.join(".git").metadata()'])
        if 'sha' in m:
            m['obs']=measure(k)
            assert m['selection']==expected[t+'-ref']['selection']
        save(result,m)
def eligible(t):
    ref=load(D/'gates.json')[t+'-ref']
    for r,d in sessions():
        if r['task']!=t:continue
        k=r['id']
        m=load(D/'grades'/(k+'.json'))
        if 'failure' in m:continue
        wrong,same,_=classify(m['obs'],ref,ref)
        if not wrong and same:yield k

def ticks():
    return list(map(int,next(s for s in Path('/proc/stat').read_text().splitlines()
                     if s.startswith('cpu12 ')).split()[1:9]))
def runtime():
    os.sched_setaffinity(0,{4})
    controls=load(D/'controls.json')
    variants={t:[t+'-ref',t+'-fix',*eligible(t)] for t in ['covered','relaxed']}
    for keys in variants.values():
        for k in keys:
            m=controls[k] if k in controls else load(D/'grades'/(k+'.json'))
            assert m['sha']==sha(W/'bin'/k)
    rng=random.Random(1919)
    rows=[]
    for j in range(10):
        for t,i in rng.sample([(t,i) for t in variants for i in range(2)],4):
            order=rng.sample(variants[t],len(variants[t]))
            before=ticks()
            ns={k:cli(k,'load',modes[i],bench=True) for k in order}
            delta=[a-b for a,b in zip(ticks(),before)]
            rows.append(dict(task=t,mode=i,round=j,order=order,ns=ns,sibling=delta))
    save(D/'times.json',rows)
if __name__=='__main__':
    if 'tidy' in sys.argv:tidy()
    if 'grade' in sys.argv:grade()
    if 'time' in sys.argv:runtime()
