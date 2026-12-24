"""Reproduce the minimal failure with a release build after all timing is complete."""
from measure import *

def reproduce():
    prepare(15,'stale',W/'clean')
    run('cargo','build','--release','--bin','rg','--locked','--offline','-j8',
        '--target-dir',W/'empty',cwd=W/'clean')
    stale=binary(15,'stale')
    shutil.copy2(W/'empty/release/rg',stale)
    step=load(file(15))
    results={}
    for a in ['A','B','C','stale']:
        exe=binary(15,a)
        tree=step[a]['proposal']
        outcome=witness(exe)
        assert outcome==step['tests'][tree]['witness']
        results[a]=dict(tree=tree,sha=sha(exe),witness=outcome)
    dump(D/'release-witness.json',results)
if __name__=='__main__':reproduce()
