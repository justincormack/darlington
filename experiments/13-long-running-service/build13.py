"""One clean source tree per patch set. Training and final builds share a source."""
import os, sys, subprocess as sp, time, hashlib, shutil, json, re
from pathlib import Path
E=Path(__file__).resolve().parent
W=E.parents[1]/'.lake/rust13'
D=E/'data'
TARGET='x86_64-unknown-linux-gnu'
PIN='cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8'
ENV=dict(os.environ,LC_ALL='C',RUSTUP_TOOLCHAIN='1.99.1')
for k in ['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','LLVM_PROFILE_FILE','CARGO_TARGET_DIR']:
    ENV.pop(k,None)

def sha(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def save(k,v):
    (D/(k+'.json')).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')

def load(k):
    return json.loads((D/(k+'.json')).read_text())

def cmd(*args,src=W):
    return sp.check_output(args,cwd=src,env=ENV,text=True).strip()

def prepare(name,patches):
    d=W/name
    if not d.exists(): cmd('git','clone','-q',W/'src',d)
    assert cmd('git','rev-parse','HEAD',src=d)==PIN
    assert not cmd('git','diff','HEAD',src=d)
    for p in patches: cmd('git','apply',E/(p+'.patch'),src=d)
    return d

def build(a,d,flags='',training=None):
    args=['cargo','build','--release','--target',TARGET,'--locked','--offline','-j8','-p','pelikan-segcache']
    t=time.monotonic()
    with (W/(a+'.log')).open('w') as out:
        sp.run(args,cwd=d,env=dict(ENV,RUSTFLAGS=flags),stdout=out,stderr=out,check=True)
    elapsed=time.monotonic()-t
    log=(W/(a+'.log')).read_text()
    shutil.copy2(d/'target'/TARGET/'release/pelikan-segcache', W/a)
    instr='__llvm_prf' in cmd('readelf','-SW',W/a)
    assert instr==('profile-generate' in flags)
    diff=sp.check_output(['git','diff','HEAD'],cwd=d)
    r=dict(sha=sha(W/a),pin=PIN,patch=hashlib.sha256(diff).hexdigest(),lock=sha(d/'Cargo.lock'),
           flags=flags.replace(str(W),'$W'),args=args,seconds=round(elapsed,2),
           profile_warnings=[s for s in log.splitlines() if re.search('warning.*(profile|mismatch)',s,re.I)][:12],
           text=int(cmd('size',W/a).splitlines()[-1].split()[0]),training=training)
    save('build-'+a,r)
    print(a,r,flush=True)

if __name__=='__main__':
    arm=sys.argv[1]
    build(arm,prepare('src' if arm=='A' else 'src-'+arm,sys.argv[2:]))
