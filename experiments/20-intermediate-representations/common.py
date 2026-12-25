from pathlib import Path
import subprocess as sp, os, time, tempfile, json, hashlib, shutil, sys, random
E=Path(__file__).resolve().parent
W=Path(os.getenv('W',E.parents[1]/'.lake/lean20')).resolve()
D=E/'data'
tasks=['compact','bits','ring']
def save(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,indent=1,sort_keys=True,ensure_ascii=False)+'\n')
def read(path):return json.loads(path.read_text())
def digest(b):return hashlib.sha256(b).hexdigest()
def hashes(d):
    return {p.name:digest(p.read_bytes()) for p in sorted(d.iterdir()) if p.is_file()}
def lean(d,*args,limit=60):
    return sp.run(['lean','-j2',*args],cwd=d,env=dict(os.environ,LEAN_PATH='.'),timeout=limit,
                  stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
def modules(arm):
    return ['Task']+(['Steps'] if arm!='A' else [])+(['Proofs'] if arm=='D' else [])
def packet(d,task,arm):
    src=E/task
    shutil.copy(E.parents[1]/'lean-toolchain',d)
    costs={}
    for name in modules(arm):
        shutil.copy(src/(name+'.lean'),d)
        t=time.monotonic()
        c=lean(d,'-o',name+'.olean',name+'.lean')
        assert c.returncode==0,c.stdout
        costs[name]=time.monotonic()-t
    if arm in 'CD':shutil.copy(src/'Claims.txt',d)
    return costs
def observations(k):
    import gzip
    path=D/'runs'/k
    r=read(path/'result.json')
    raw=(path/'observations.json.gz').read_bytes()
    assert digest(raw)==r['archive']
    x=json.loads(gzip.decompress(raw))
    assert [digest(v.encode()) for v in x['sources']]==[h for _,h in r['snapshots']]
    return r,x
