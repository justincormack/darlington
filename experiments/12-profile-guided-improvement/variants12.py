"""Materialise the pinned checkout plus committed patches, with no ambient edits."""
from app12 import *

PATCHES={'H':['hyperlink'],'I':['ignore'],'C':['hyperlink','ignore']}


def prepare(variant):
    src='rg-'+variant
    d=WORK/src
    reset(d)
    run(['git','clone','-q',WORK/'rg',d])
    for patch in PATCHES[variant]:
        run(['git','apply',HERE/'patches'/(patch+'.patch')],d)
    run(['git','diff','--check'],d)
    return src


def tests(src):
    p=sp.run(['cargo','test','--workspace','--locked','--offline','--target',TARGET,'-j','8'],
             cwd=WORK/src,env=ENV,capture_output=True,text=True)
    (WORK/(src+'.log')).write_text(p.stderr+p.stdout)
    assert not p.returncode,p.stdout[-1300:]+p.stderr[-800:]
    counts=re.findall(r'test result: ok. (\d+) passed; (\d+) failed; (\d+) ignored',p.stdout)
    assert counts
    record('tests-'+src,dict(zip(['passed','failed','ignored'],[sum(map(int,col)) for col in zip(*counts)])))


if __name__=='__main__':
    for v in sys.argv[1:]:
        if v=='rg':
            tests(v)
        else:
            s=prepare(v)
            build(v,s)
            check(binary(v),'dev')
            tests(s)
