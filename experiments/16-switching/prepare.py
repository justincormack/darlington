"""Measure each unique source once. Keep shared dependencies and tests out of switching."""
from schedule import *
import re,sys,shutil
sys.path.insert(1,str(D.parent.parent/'14-software-evolution'))
import replay
from replay import files,identity,sync,apply,export,gate,git
ORDER=(D.parent.parent/'15-conditional-evolution/data/order.txt').read_text().splitlines()
replay.H=Path(os.environ.get('H',W/'history'))
PATCH=D.parent/'mapped.patch'
def binary(i,a):return W/'bin'/f'{i}-{a}'
def record(i,a):return D/'builds'/f'{i:02}-{a}.json'
def build(i,a):
    src=W/'export'
    export(ORDER[i],src)
    if a=='M':apply(src,[PATCH])
    key=identity(files(src))
    root=W/'build'
    sync(src,root)
    target=W/'target'
    start=time.monotonic()
    p=sp.run(['cargo','build','--release','--bin','rg','--offline','--locked','-j8','--target-dir',target],
             env=replay.ENV,cwd=root,capture_output=True)
    wall=time.monotonic()-start
    (W/f'{i}-{a}.log').write_bytes(p.stderr)
    assert not p.returncode,p.stderr[-1200:]
    exe=binary(i,a)
    shutil.copy2(target/'release/rg',exe)
    g=gate(src,'shared',i)
    assert g['counts'][1]==0
    r=dict(sha=sha(exe),step=i,version=a,upstream=ORDER[i],tree=key,lock=sha(src/'Cargo.lock'),bytes=exe.stat().st_size,
           compiled=re.findall(r'^\s*Compiling (\S+)',p.stderr.decode(),re.M),build_s=wall,gate=g)
    dump(record(i,a),r)
    print(i,a,round(wall,3),g['counts'],round(g['seconds'],3),r['sha'][:12],flush=True)
if __name__=='__main__':
    (W/'bin').mkdir(exist_ok=True)
    for i in STEPS:
        for a in 'RM':
            if not record(i,a).exists():build(i,a)
            assert sha(binary(i,a))==load(record(i,a))['sha']
