"""Instrument a separate copy to confirm dynamic dispatch at and near powers of two."""
from grade import *
def trace(body,stage):
    marker='def maskedIndex (c j : Nat) : Nat :='
    assert body.count(marker)==1
    text=body.replace(marker,marker+' dbgTrace "USE_MASK" fun _ =>')
    text+='\n#eval show IO Unit from do\n  for c in [0,1,2,3,4,7,8,9,15,16,17,31,32,33] do\n    dbg_trace "BEGIN {c}"\n    let ops := (List.range 96).flatMap fun i => [some i, some i, none]\n    IO.println ((target c ops).1.length)\n'
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        setup(d,stage)
        (d/'Test.lean').write_text(text)
        p=lean(d,'Test.lean')
        if p.returncode:return {'error':p.stdout[:500]}
        counts={}
        for line in p.stdout.splitlines():
            if line.startswith('BEGIN '):c=int(line.split()[1]);counts[c]=0
            elif line=='USE_MASK':counts[c]+=1
        return dict(counts=counts,ok=len(counts)==14 and all((x>0)==(c>0 and c&(c-1)==0) for c,x in counts.items()))
