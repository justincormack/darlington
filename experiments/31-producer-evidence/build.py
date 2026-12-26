"""Build from archived sources. Identical PIC files for all consumers."""
from pathlib import Path
import hashlib, json, subprocess as sp,sys
R=Path(__file__).resolve().parent
W=R.parents[1]/'.lake/e31'
D=R/'data'
def sha(b):return hashlib.sha256(b).hexdigest()
def build(key,path,opt='3'):
    d=W/key
    d.mkdir(exist_ok=True,parents=True)
    obj=d/'leaf.o'
    args={'.S':['gcc','-c'],'.ll':['clang-19','-march=x86-64-v3','-O'+opt,'-c','-fPIC'],
          '.rs':['rustc','--edition=2021','--crate-type=lib','--crate-name=leaf','--emit=obj','-Cpanic=abort','-Ctarget-cpu=x86-64-v3','-Copt-level='+opt]}[path.suffix]
    res=dict(source=str(path.name),hash=sha(path.read_bytes()),commands=[],pads={})
    def run(cmd):
        res['commands'].append([str(a).replace(str(d),'OUT').replace(str(path),'SRC') for a in cmd])
        sp.run(cmd,check=True)
    run([*args,path,'-o',obj])
    for pad in [0,32]:
        so=d/f'{pad}.so'
        run(['ld','-shared','-z','noexecstack','--build-id=none',f'-Ttext={hex(0x2000+pad)}',obj,'-o',so])
        res['pads'][pad]=sha(so.read_bytes())
    return res
if __name__=='__main__':
    print(json.dumps({k:build(k,next((R/'src').glob(k+'.*'))) for k in sys.argv[1:]},indent=1))
