from control import *
from trace import *
def validate():
    rows={}
    for new in [False,True]:
        control(new)
        root=W/('new' if new else 'old')
        src='import Spec\n'+'\n'.join((root/(f+'.lean')).read_text().split('\n',1)[1] for f in ['Engine','Laws','Verify'])
        for label,body in [
            ('flat','def target := fun c => flat FLAG c (wrap c)\ntheorem answer : Goal target := answerFlat'),
            ('blocks','def target := blocked FLAG\ntheorem answer : Goal target := answerBlocks'),
            ('mask','def target := masked FLAG\ntheorem answer : Goal target := answerMask\ndef useMask := eligible\ntheorem maskDomain := isPower')]:
            stage={'flat':'policy','blocks':'merge','mask':'port'}[label] if new else label
            body=src+'\n'+body.replace('FLAG',str(new).lower()).replace('theorem maskDomain :=','theorem maskDomain : ∀ c : Nat, useMask c = true ↔ ∃ k : Nat, c = 2 ^ k :=')
            tests={stage:body}
            if stage=='flat':
                tests.update(gap=body.replace(':= answerFlat',':= by sorry'),weak=body.replace(': Goal target := answerFlat',': True := trivial'),
                    unapproved=body.replace('theorem answer', 'axiom shortcut : Goal target\ntheorem answer').replace(':= answerFlat',':= shortcut'))
            if stage=='policy':tests.update(stale=body.replace('fun c => flat true','fun c => flat false'))
            if stage=='mask':tests.update(badmask=body.replace('def useMask := eligible','def useMask (_ : Nat) := true'))
            if stage=='flat':
                tests['drain']=body+'\ndef batched c ops := target c (expand ops)\ntheorem batch_ok : BatchGoal batched := fun c ops => answer c (expand ops)\n'
            for name,code in tests.items():
                with tempfile.TemporaryDirectory() as tmp:
                    d=Path(tmp)
                    setup(d,'drain' if name=='drain' else stage)
                    g=check(d,code,'drain' if name=='drain' else stage,'A')
                    assert g['ok']==(name==stage or name=='drain'),(name,g.get('log','')[:500],g.get('diagnostics','')[:400])
                    g.pop('edges',None)
                    rows[name]=g
    code=(E/'control/Engine.lean').read_text().replace('def mask (c j : Nat) :=','def maskedIndex (c j : Nat) : Nat :=').replace('(mask c)','(maskedIndex c)')+'\ndef target := masked false\n'
    rows['trace']=trace(code,'mask')
    assert rows['trace']['ok'],rows['trace']
    save(D/'validation.json',rows)
if __name__=='__main__':validate()
