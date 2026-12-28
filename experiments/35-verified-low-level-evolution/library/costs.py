"""Rebuild one worker, retain the independent adapter object across edits."""
import json
from pathlib import Path
import resource
import subprocess
import time
from hashlib import sha256

def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime

def step(cwd,*cmd):
    t,w=cpu(),time.monotonic()
    subprocess.run(cmd,cwd=cwd,check=True)
    return [round(time.monotonic()-w,5),round(cpu()-t,5)]

root=Path.cwd()/'bench'
for lang,ext in [('A','rs'),('B','S')]:
    d=Path('build/recompile')/lang
    d.mkdir(parents=True,exist_ok=True)
    for stage in ('base','continuous/madd','continuous/layout','caller/alias'):
        src=(Path(lang)/(stage+'.'+ext)).resolve()
        rec=dict(stage=stage,language=lang)
        if stage=='base':
            rec['common']=step(d,'gcc','-O3','-c',root/'driver.c',root/'adapter.c')
            rec['pad']=step(d,'gcc','-c','-DSHIFT=0',root/'pad.S','-o','pad.o')
        if ext=='rs':
            rec['compile']=step(d,'rustc','--crate-name','worker','--edition=2021','--crate-type',
                                'lib','--emit=obj','-O','-Cpanic=abort',src,'-o','worker.o')
        else:
            rec['compile']=step(d,'gcc','-c',src,'-o','worker.o')
        rec['link']=step(d,'gcc','-no-pie','driver.o','adapter.o','pad.o','worker.o','-o','bench0')
        rec['sha256']=sha256((d/'bench0').read_bytes()).hexdigest()
        print(json.dumps(rec))
