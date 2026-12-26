"""Only forward direct register locations to the existing validator on identical worker text."""
from score import *
import re
def locations():
    t=time.perf_counter()
    obj=W/'db.o'
    so=W/'db.so'
    sp.run(['rustc','--edition=2021','--crate-type=lib','--crate-name=leaf','--emit=obj',
            '-Cpanic=abort','-Ctarget-cpu=x86-64-v3','-Copt-level=3','-Cdebuginfo=2','src/RT.rs','-o',obj],check=True)
    sp.run(['ld','-shared','-z','noexecstack','--build-id=none','-Ttext=0x2000',obj,'-o',so],check=True)
    raw=sp.check_output(['llvm-dwarfdump-19','--debug-info',so],text=True)
    code=decode(W/'RT/0.so')
    def text(d):return b''.join(v.bytes for v in d.values())
    assert text(decode(so))==text(code)
    h=index('first.json.gz')['RT']['B']['headers']
    partial={a:dict(k=v['k'],regs={}) for a,v in h.items()}
    for item in re.split(r'0x[0-9a-f]+:\s+DW_TAG_',raw):
        name=re.search(r'DW_AT_name\s+\("(x|y|i|sum|n)"\)',item)
        if not name:continue
        for lo,hi,r in re.findall(r'\[(0x\w+), (0x\w+)\): DW_OP_reg\d+ (\w+)',item):
            for a,cut in partial.items():
                if int(lo,16)<=8192+int(a)<int(hi,16):
                    cut['regs'][r.lower()]=name[1]
    for a,cut in partial.items():assert cut['regs'].items()<=h[a]['regs'].items()
    return dict(debug=hashfile(so),text=sha(text(code)),elapsed=time.perf_counter()-t,
                partial=pair('RT','map',partial),completed=pair('RT','map',h))
if __name__=='__main__':
    a=locations()
    print(a['elapsed'],a['partial']['headers'],a['partial']['ok'],a['completed']['ok'])
    if 'write' in sys.argv:cli.write(D/'locations.json.gz',a)
