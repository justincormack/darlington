"""Perturb linked layout with unused code after Grid. Verify real addresses."""
from tools11 import WORK,run,sha,save,compiler,read
from measure11 import sample,analyse,CASES,SOURCES,DEV
import re
import sys
import shutil
import time
from statistics import median

BASE=['A-packed','A-edit','B3-packed','B3-edit','C3-edit']
SOURCES['layout']=[s+suffix+'-pair' for s in BASE for suffix in ('','p','pp')]
CASES['layout']=[DEV[i] for i in (2,5)]


def layout():
    rows=[]
    for base in BASE:
        arm,style=base.split('-')
        orig=WORK/(base+'-normal')
        cmd=compiler('A' if arm=='A' else 'B')+([] if arm=='A' else ['-O3'])
        modules=['cells','observer']
        if style=='edit':
            modules+=['window','raw' if arm=='C3' else 'reductions']
        modules+=['grid']
        seen=set()
        for i,n in enumerate([0,1,5]):
            label=base+'p'*i
            d=WORK/(label+'-normal')
            d.mkdir(exist_ok=True)
            if n:
                for m in modules+['driver']:
                    for ext in ('.cmi','.cmx','.o'):
                        shutil.copy(orig/(m+ext),d/(m+ext))
                pad=''.join(f'let pad{j} x = (x lxor {777+j}) + {j}\n' for j in range(n))
                (d/'pad.ml').write_text(pad)
                run(cmd+['-I','+unix','unix.cmxa',*[m+'.cmx' for m in modules],
                         'pad.ml','driver.cmx','-o','grid'],d)
            nm=run(['nm','-S',d/'grid']).stdout
            def symbol(name):
                m=re.search(r'^(\w+) (\w+) T camlGrid(?:__|\.)'+name+r'_\w+$',nm,re.M)
                return m[1],int(m[2],16)
            addr,size=symbol('apply')
            seen.add(addr)
            rows.append([label,n,sha(d/'grid'),addr,size,*symbol('stream'),*symbol('update_packet')])
        assert len(seen)==3,seen
    save('layout-build','label pads binary apply size stream bytes update_packet length',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        layout()
        sample('layout')
    analyse('layout')
