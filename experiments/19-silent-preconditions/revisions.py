"""Keep intermediate source deltas to distinguish a later reformat from a repair."""
from evaluate import *
import difflib
def retain():
    revisions={}
    for r,d in sessions():
        k=r['id']
        delta=[]
        for j,(dt,h) in enumerate(r['edits'][:-1],1):
            early=W/k/str(j)
            later=W/k/str(j+1)
            assert sha(early)==h and sha(later)==r['edits'][j][1]
            diff=difflib.unified_diff(early.read_text().splitlines(),later.read_text().splitlines(),
                fromfile=str(j),tofile=str(j+1),lineterm='')
            delta.append('\n'.join(diff)+'\n')
        if delta:revisions[k]=delta
    save(D/'revisions.json',revisions)

def intermediates():
    revisions=load(D/'revisions.json')
    for r,d in sessions():
        changes=revisions.get(r['id'],[])
        assert len(changes)==max(0,len(r['edits'])-1)
        if not changes:continue
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'dir.rs'
            path.write_text(integrate(r,d))
            for j in reversed(range(len(changes))):
                sp.run(['patch','--batch','--silent','--fuzz=0','-R',path],cwd=tmp,
                       input=changes[j].encode(),check=True)
                assert sha(path)==r['edits'][j][1]
                yield r,j,path.read_text()

def replay():
    for _ in intermediates():pass
if __name__=='__main__':
    retain()
    replay()
