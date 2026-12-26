"""Adjudicate different spellings of live-ins and verify unchanged registers."""
from bindings import *
import ast
import kit

@functools.lru_cache(None)
def untouched(k,r):
    code,_=kit.decode(W/'links'/k)
    region=roles[k]
    assert r in ('rdi','rsi')
    aliases={r,'e'+r[1:],r[1:],r[1:]+'l'}
    c=[op for op in code if region['header']<=op.address<=region['back']]
    assert len(c)==refs[k]['count']
    return all(not (aliases & {op.reg_name(z) for z in sum(op.regs_access(),[])}) for op in c)

def justified(k,out):
    assert positions(out,k) and out['evidence']
    original=roles[k]['roles']
    reported=out['roles']
    assert set(reported)<=set(original)
    width=refs[k]['k']
    eq={f'floor((n-i)/{width})':f'floor(n/{width})-i/{width}',
        f'n%{width}':f'n-floor(n/{width})*{width}'}
    for r,x in original.items():
        if r not in reported:
            assert untouched(k,r) and (x=='input' or x==f'n%{width}')
        elif reported[r]!=x:
            assert reported[r]==eq[x]

def audit():
    counts=collections.Counter()
    for j in jobs:
        for s in range(4):
            src=read(archive(j,s))['watched']['checker.py']
            # Source inspection separately checks that the optional argument
            # is named hint. Verify no expression reads it, in any version.
            assert not [n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.Name) and n.id=='hint']
            a=read(path(j,s,False))
            for m,q in a.items():
                for k,r in q['rows'].items():
                    out=r['result']
                    assert out==a['blind']['rows'][k]['result']
                    counts[m,out['status']]+=1
                    if k in roles and out['status']=='ok':justified(k,out)
    return counts

if __name__=='__main__':print(audit())
