import hashlib,json,os,subprocess as sp,time,sys,random,shutil,statistics as st
from pathlib import Path
E=Path(__file__).resolve().parent
D=E/'data'
W=Path(os.environ.get('W',E.parents[1]/'.lake/rust14')).resolve()
ENV=dict(os.environ,RUSTUP_TOOLCHAIN='1.99.1',LC_ALL='C',GIT_CEILING_DIRECTORIES=str(W),
         CARGO_NET_OFFLINE='true',RAYON_NUM_THREADS='8')
for key in ['RUSTFLAGS','CARGO_INCREMENTAL','CARGO_TARGET_DIR','RUSTC_WRAPPER','RIPGREP_CONFIG_PATH','CARGO_ENCODED_RUSTFLAGS']:
    ENV.pop(key,None)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(f):return digest(Path(f).read_bytes())
def dump(f,x):
    f=Path(f)
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(x,sort_keys=True,indent=1)+'\n')
def load(f):return json.loads(Path(f).read_text())
def run(*args,cwd=W,**kw):
    return sp.check_output(args,cwd=cwd,env=ENV,**kw)
def command(exe,q):
    return [str(exe),'--no-config','-j1','--color','never','--no-heading','--block-buffered',*q,'src']
def query(exe,group,i,check=False,extra=()):
    q=load(W/(group+'.json'))['queries'][i]
    t=time.perf_counter_ns()
    p=sp.run(['taskset','-c','4',*extra,*command(exe,q)],cwd=W/group,env=ENV,
             stdout=sp.PIPE if check else sp.DEVNULL,stderr=sp.PIPE)
    ns=time.perf_counter_ns()-t
    assert p.returncode==int(i==1),(exe,q,p.returncode,p.stderr[:400])
    if check:return [p.returncode,len(p.stdout),digest(p.stdout),digest(p.stderr)]
    return ns
