"""Experiment 14's section offset control, tracking the function actually edited here."""
from timing import *
import offset
def address(exe):
    names=run('nm','-n',exe).decode().splitlines()
    return next(int(s.split()[0],16) for s in names if s.endswith('Ignore14add_child_path'))
offset.address=address
if __name__=='__main__':
    verify()
    for i in [30,15,0]:
        assert load(buildfile(i,'B','release'))['sha']==load(buildfile(i,'C','release'))['sha']
        offset.inspect_offset(i)
    for i in [0,15,30]:
        arms={a:binary(i,a) for a in ['A','B','As16','Bs16','As48','Bs48']}
        measure(i,arms,'offset')
