"""Run Experiment 14's build protocol on each verified branch, preserving delivery order."""
from replay15 import *
from builds import binary,buildfile
def prepare(i,a,dest):
    record=load(file(i))
    tree=W/'export'
    export(record['rev'],tree)
    edit=selected(a,i)
    if edit:apply(tree,[edit])
    assert identity(files(tree))==record[a]['proposal'],(i,a)
    sync(tree,dest)
builds.source=prepare
def jobs():
    for i in range(31):
        for j,mode in enumerate(['dev','release']+(['repeat'] if i in [0,15,30] else [])):
            k=(i+j)%3
            for a in 'ABC'[k:]+'ABC'[:k]:yield i,a,mode
if __name__=='__main__':
    (W/'binaries').mkdir(exist_ok=True)
    assert len(list((D/'steps').glob('*.json')))==31
    for i,a,m in jobs():
        path=buildfile(i,a,m)
        if not path.exists():builds.build(i,a,m)
        r=load(path)
        assert r['tree']==load(file(i))[a]['proposal']
        if m!='dev':assert sha(binary(i,a,m))==r['sha']
