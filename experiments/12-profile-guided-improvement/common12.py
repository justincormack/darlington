"""Shared experiment bookkeeping. Run from this directory with Python 3.13."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import time
from statistics import median,mean

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WORK=ROOT/'.lake/rust12'
DATA=HERE/'data'
WORK.mkdir(parents=True,exist_ok=True)
TARGET='x86_64-unknown-linux-gnu'
CPU=int(os.getenv('BENCH_CPU','4'))
RUST='1.99.1'
ENV=dict(os.environ,RUSTUP_TOOLCHAIN=RUST,LC_ALL='C',RIPGREP_CONFIG_PATH='')
for key in ['LLVM_PROFILE_FILE','CARGO_ENCODED_RUSTFLAGS','CARGO_TARGET_DIR','RUSTFLAGS']:
    ENV.pop(key,None)


def run(args,cwd=WORK,env=ENV,**kw):
    p=sp.run(args,cwd=cwd,env=env,capture_output=True,text=True,errors='replace',**kw)
    if p.returncode:
        raise RuntimeError(f'{args} in {cwd}\n{p.stdout[-500:]}\n{p.stderr[-2000:]}')
    return p.stdout


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def save(name,keys,rows):
    with (DATA/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(keys.split())
        w.writerows(rows)


def read(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def record(name,obj):
    (DATA/(name+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')


def load(name):
    return json.loads((DATA/(name+'.json')).read_text())


def reset(d):
    assert WORK in d.resolve().parents
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)


def llvm():
    return Path(run(['rustc','--print','sysroot']).strip())/'lib/rustlib'/TARGET/'bin/llvm-profdata'


def clean(s):
    return s.replace(str(WORK),'$W').replace(str(Path.home()),'$HOME')


def cargo(source,out,exe,flags='',extra=(),emit=False):
    # Never feed linker-only switches to dependency builds.
    tool='rustc' if extra else 'build'
    cmd=['cargo',tool,'--release','--locked','--offline','--target',TARGET,
         '-j','8','-vv','--bin',exe]
    if exe=='activity-grid':
        cmd+=['--features','recycle','--config','profile.release.lto="off"',
              '--config','profile.release.codegen-units=16','--config','profile.release.opt-level=3']
    if extra:
        cmd+=['--',*extra]
    target=source/'target12'
    env=dict(ENV,CARGO_TARGET_DIR=str(target),RUSTFLAGS=flags)
    t=time.monotonic()
    p=sp.run(cmd,cwd=source,env=env,text=True,capture_output=True)
    sec=round(time.monotonic()-t,2)
    log=out.with_suffix('.log')
    log.write_text(p.stderr)
    if p.returncode:
        raise RuntimeError(p.stderr[-2500:])
    shutil.copy2(target/TARGET/'release'/exe,out)
    warnings=[clean(line.strip())[:250] for line in p.stderr.splitlines()
              if re.search('mismatch|out.of.date|missing.*profile|profile.*missing|warning:',line,re.I)
              and 'Running ' not in line]
    return dict(cmd=clean(' '.join(cmd)),flags=clean(flags),seconds=sec,
                warnings=len(warnings),examples=warnings[:4],binary=sha(out))


def profile(d,build,train):
    raw=d/'raw'
    reset(raw)
    instrument=d/'instrument'
    config=build(instrument,'-Cprofile-generate='+str(raw))
    assert '__llvm_prf' in run(['readelf','-SW',instrument])
    t=time.monotonic()
    requests=train(instrument)
    seconds=round(time.monotonic()-t,3)
    files=sorted(raw.glob('*.profraw'))
    assert files and all(f.stat().st_size for f in files)
    prof=d/'merged.profdata'
    run([llvm(),'merge','-o',prof,*files])
    counts=run([llvm(),'show','--all-functions','--counts',prof])
    (d/'counts').write_text(counts)
    assert re.search(r'Maximum function count: [1-9]',counts)
    return dict(instrument=config,raw=[sha(f) for f in files],profile=sha(prof),
                train_seconds=seconds,requests=requests,summary=counts.splitlines()[-6:])


def metrics(exe):
    sections=run(['readelf','-SW',exe])
    assert '__llvm_prf' not in sections
    size=run(['size','-A',exe])
    return dict(binary=sha(exe),file_bytes=exe.stat().st_size,
                text=int(re.search(r'^\.text\s+(\d+)',size,re.M)[1]),
                size_text=int(run(["size",exe]).splitlines()[-1].split()[0]))


def ticks():
    return {r[0]:list(map(int,r[1:9])) for s in Path('/proc/stat').read_text().splitlines()
            if (r:=s.split())[0].startswith('cpu')}


def pressure():
    return {p:Path('/proc/pressure',p).read_text().splitlines()[0] for p in ['cpu','io']}


def start():
    os.sched_setaffinity(0,{CPU})
    return ticks(),pressure(),time.monotonic()


def finish(tag,initial):
    before,psi,t=initial
    idle={}
    for k,v in ticks().items():
        dt=sum(v)-sum(before[k])
        idle[k]=[dt,v[3]-before[k][3]]
    record(tag+'-cpu',dict(core=CPU,seconds=round(time.monotonic()-t,2),idle=idle,
                           start=psi,end=pressure()))


def band(xs):
    assert len(xs)==9
    return [round(sorted(xs)[i],5) for i in (4,1,7)]
