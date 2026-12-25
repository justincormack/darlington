from common import *
import re,concurrent.futures
def checker(stage,arm,mode):
    roots={}
    if mode!='reference':roots.update(target=None,answer='Goal target')
    if mode=='reference' or arm in 'BC':
        roots.update(reference=None,reference_ok='Goal reference')
        if mode!='reference':roots['bridge']='∀ c ops, target c ops = reference c ops'
    if mode!='reference' and stage in ('mask','port'):
        roots.update(useMask=None,maskDomain='∀ c : Nat, useMask c = true ↔ ∃ k : Nat, c = 2 ^ k')
    if mode!='reference' and stage=='drain':
        roots.update(batched=None,batch_ok='BatchGoal batched')
    text=(E/'Check.in').read_text()
    return text.replace('EXAMPLES','\n'.join('example : '+t+' := '+n for n,t in roots.items() if t)).replace('ROOTS',','.join('`'+n for n in roots))
def review(body):
    for line in body.splitlines():
        if line.strip().startswith('import ') and set(line.split('--')[0].split()[1:])-{'Spec','Std'}:return 'import'
    if re.search(r'(?m)^\s*(?:unsafe |run_cmd|axiom |elab |macro |meta |initialize |#eval|@\[extern)|\bnative_decide\b',body):return 'trust'
    return ''
def check(d,body,stage,arm):
    result={'sha':sha(body),'ok':False}
    if problem:=review(body):return dict(result,error=problem)
    (d/'Solution.lean').write_text(body)
    t=time.monotonic()
    p=lean(d,'-o','Solution.olean','Solution.lean')
    result.update(build=time.monotonic()-t,compiled=p.returncode==0,log=p.stdout)
    if p.returncode:return result
    result['target']=bool(re.search(r'\bdef\s+target\b',body))
    mode='complete' if re.search(r'\b(?:theorem|lemma|def)\s+answer\b',body) else 'reference'
    if mode=='reference' and 'reference_ok' not in body:return result
    (d/'Check.lean').write_text(checker(stage,arm,mode))
    t=time.monotonic()
    p=lean(d,'Check.lean')
    result['checking']=time.monotonic()-t
    if p.returncode or not p.stdout.endswith('ACCEPT\n'):
        return dict(result,error='check',diagnostics='\n'.join(l for l in p.stdout.splitlines() if not l.startswith('EDGE ')))
    result.update(ok=mode=='complete',reference=mode=='reference' or arm in 'BC',
                  axioms=[l for l in p.stdout.splitlines() if l.startswith('AX ')],
                  edges=[json.loads(l[5:]) for l in p.stdout.splitlines() if l.startswith('EDGE ')])
    return result
def grade(k):
    x=readrun(k)
    assert not x['changed'],k
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        setup(d,x['stage'])
        assert all(x['initial'][p]==h for p,h in files(d).items())
        for ts,src in x['drafts']:
            try:g=check(d,src,x['stage'],x['arm'])
            except sp.TimeoutExpired:g=dict(ok=False,error='grading limit',sha=sha(src))
            rows.append(dict(time=ts,**g))
    gz(runpath(k)/'grades.json.gz',rows)
    print(k,''.join('+' if g['ok'] else 'r' if g.get('reference') else 'c' if g.get('compiled') else '-' for g in rows),flush=True)
def grades(k):return unpack(runpath(k)/'grades.json.gz')
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(grade,sys.argv[1:] or sorted(d.name for d in (D/'runs').iterdir())))
