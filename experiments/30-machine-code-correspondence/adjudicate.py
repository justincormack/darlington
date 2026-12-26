"""Apply a uniform live handoff requirement to the reviewed concrete claims."""
from summarize import *
from role_audit import audit

def adjudicate():
    audit()
    decisions={}
    for j in jobs:
        notes=read_notes(j)
        assert len(notes)==4
        for s,note in enumerate(notes):
            src=read(path(j,s,False))['blind']['rows']
            omitted={}
            for key,h in roles.items():
                result=src[key]['result']
                if result['status']!='ok':continue
                for r in set(h['roles'])-set(result['roles']):
                    i=key.split('.')[0]
                    assert (i,r) in {('4fe907','rsi'),('9b05d2','rsi'),('cc9a50','rdi')}
                    omitted[i]=r+'='+h['roles'][r]
            decisions[f'{j}-{s}']=dict(stage=note['stage'],review=digest(note),
                 recommended=sorted(omitted) if j in ('T3','D2') else [],
                 missing=omitted,exclude=dict(both=sorted(omitted)))
    return decisions
if __name__=='__main__':
    out=adjudicate()
    f=D/'judgments.json'
    if 'write' in sys.argv:write(f,out)
    assert out==read(f)
