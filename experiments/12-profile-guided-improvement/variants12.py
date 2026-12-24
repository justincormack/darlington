"""Materialise the pinned checkout plus committed patches, with no ambient edits."""
from app12 import *

PATCHES={'H':['hyperlink'],'I':['ignore'],'C':['hyperlink','ignore'],
         'R':['upstream'],'T':['upstream','hyperlink','ignore']}


def prepare(variant):
    src='rg-'+variant
    d=WORK/src
    reset(d)
    run(['git','clone','-q',WORK/'rg',d])
    for patch in PATCHES[variant]:
        path=HERE/'patches'/(patch+'.patch')
        extra=[]
        if variant=='T' and patch=='hyperlink':
            # The upstream standard printer already checks the same format.
            probe=sp.run(['git','apply','--check',path],cwd=d,env=ENV,capture_output=True,text=True)
            assert probe.returncode and 'standard.rs' in probe.stderr
            (DATA/'port.txt').write_text(clean(probe.stderr))
            extra=['--exclude=crates/printer/src/standard.rs']
        run(['git','apply',*extra,path],d)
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
