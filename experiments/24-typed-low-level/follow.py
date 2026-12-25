"""Unscored matched capacity policies. No change to search nominations."""
from replay24 import *

EXTRA=['runs4','runs5']
def variants():
    s=examples.runs(True)
    repair=s.replace('target','original').replace('answer','original_ok')+(ROOT/'Repair.in').read_text()
    s=examples.runs()
    lower=s.replace('def reserve (_ : Words) : Nat := 32',
        'def reserve (limit : Nat) (xs : Words) : Nat := min xs.size (32 + 2*(xs.size / limit))').replace('(reserve xs)','(reserve limit xs)')
    return [repair,lower]

if __name__=='__main__':
    setup('runs')
    for k,src in zip(EXTRA,variants()):
        CONTROLS[k]='runs'
        b=build_one(k,0,dict(src=src,sha=sha(src),proof=True))
        print(k,sum(len(g['flags']) for g in b['diag']))
        write(file(k),[b])
        write(pfile(k),place(b))
