from pathlib import Path
import os, subprocess as sp, json, hashlib, shutil, time, random, statistics as st
E=Path(__file__).resolve().parent
W=Path(os.getenv('W',E.parents[1]/'.lake/rust18')).resolve()
D=E/'data'
W.mkdir(parents=True,exist_ok=True)
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,sort_keys=True,indent=1)+'\n')
def load(p):return json.loads(p.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def baseline(t,kind):
    f=E/('common/update.rs' if kind=='marks' else 'evidence/reference.rs')
    s=f.read_text().replace('ids: &[usize])','ids: &[usize], amount: u64)').replace('saturating_add(1)','saturating_add(amount)')
    if kind=='direct':
        assert t=='unique'
        s=s.replace('        let start = cells.to_vec();\n','').replace('start[i]', 'cells[i]')
    if t=='correction':
        assert kind=='copy'
        s=s.replace('amount: u64','amounts: &[u64]').replace('if ids.iter()', 'if ids.len() != amounts.len() || ids.iter()')
        s=s.replace('for &i in ids','for (&i,&amount) in ids.iter().zip(amounts)')
    return s
# n, visits, seed, calls per timed sample
sparse=[(49152,192,653,2048),(98304,384,997,1024)]
jobs=dict(sparse=sparse,unique=sparse,correction=sparse,dense=[(24576,36864,947,160),(49152,73728,331,80)])
targets=dict(sparse='marks',correction='copy',unique='direct',dense='copy')
def kinds(t):
    return {'correction':['copy'],'unique':['direct','marks','copy']}.get(t,['marks','copy'])
def build(t,k,src):
    d=W/'bench'/t/k
    d.mkdir(parents=True,exist_ok=True)
    (d/'update.rs').write_text(src)
    shutil.copyfile(E/'hidden.rs',d/'main.rs')
    cmd=['rustc','+1.99.1','--edition=2024','-O','main.rs','-o','run']
    if t in ['correction','unique']:cmd+=['--cfg',dict(correction='corrected',unique='distinct')[t]]
    for args in [cmd,['./run']]:
        p=sp.run(args,cwd=d,capture_output=True,text=True,timeout=20)
        if p.returncode:return dict(ok=False,detail=p.stderr[:800])
    return dict(ok=True,checks=int(p.stdout),binary=sha(d/'run'),source=sha(d/'update.rs'))
def controls():
    meta={}
    for t in jobs:
        meta[t]={}
        for k in kinds(t):
            m=build(t,k,baseline(t,k))
            assert m['ok'],m
            meta[t][k]=m
    return meta
if __name__=='__main__':save(D/'controls.json',controls())
