from pathlib import Path
import os, time, sys, json, gzip, hashlib, tempfile, shutil, subprocess as sp, random
E=Path(__file__).resolve().parent
D=E/'data'
W=Path(os.getenv('W',E.parents[1]/'.lake/lean21')).resolve()
W.mkdir(exist_ok=True,parents=True)
toolchain=E.parents[1]/'lean-toolchain'
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
def load(p):return json.loads(p.read_bytes())
def gz(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(gzip.compress(json.dumps(x,ensure_ascii=False).encode(),mtime=0))
def unpack(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def files(d):
    return {str(p.relative_to(d)):sha(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file()}
def execin(d,args,timeout=60):
    return sp.run(args,cwd=d,env=dict(os.environ,ELAN_TOOLCHAIN=toolchain.read_text().strip(),LEAN_PATH='.'),
        stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=timeout)
def lean(d,*args):return execin(d,['lean','-j2',*args])
def spec(stage):
    if stage in ('stack','batch'):
        s=(E/'pilot/Spec.lean').read_text()
        return s if stage=='stack' else s.replace('(min 1 n)','n').replace('at most one of','up to')
    if stage=='drain':return (E/'tickets/Old.lean').read_text()+(E/'tickets/Batch.lean').read_text()
    return (E/'tickets'/('New.lean' if stage in ('policy','merge','both','port') else 'Old.lean')).read_text()
def setup(d,stage):
    shutil.copy(toolchain,d)
    (d/'Spec.lean').write_text(spec(stage))
    r=lean(d,'-o','Spec.olean','Spec.lean')
    assert r.returncode==0,r.stdout
def runpath(k):return D/'runs'/k
def readrun(k):return unpack(runpath(k)/'session.json.gz')
def submitted(k):
    x=readrun(k)
    return x['drafts'][-1][1] if x['drafts'] else ''
