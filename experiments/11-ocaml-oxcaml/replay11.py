"""Cross-language checks on the compiled OCaml service and separate event builds."""
from tools11 import HERE, WORK, DATA, run, sha, save
from service import BASE
import sys
import json

sys.path.insert(0,str(HERE.parent/'10-rust-compiler-optimisations'))
import evidence
evidence.WORK = WORK


def check_events(lines, expected):
    stream=iter(lines)
    accepted=rejected=errors=0
    for ref in expected:
        if ref is None:
            continue
        for ids,(ok,cells) in zip(*ref,strict=True):
            actual=next(stream).split()
            want=[]
            if isinstance(ids,list):
                for i in ids:
                    want.append('v'+str(i))
                    if i>=len(cells):
                        break
                if ok:
                    accepted+=1
                    seen=set()
                    for i in ids:
                        want.append('u'+str(i))
                        if i not in seen:
                            want.append('w'+str(i))
                            seen.add(i)
                else:
                    rejected+=1
                    assert all(s[0]=='v' for s in actual[:-1])
            errors+=actual!=want+['.']
    assert next(stream,None) is None
    return accepted,rejected,errors


def verify(label,kind,ref):
    cases,inputs,expected,diagnostics,lean=ref
    exe=WORK/label/'grid'
    result=run([exe,'observe',kind],stdin=inputs)
    actual=[json.loads(s) for s in result.stdout.splitlines()]
    errors={}
    for (name,_,_),x,y in zip(cases,actual,expected,strict=True):
        if y is None:
            if name=='late fault':
                assert x=='fragment',x
            else:
                assert x==diagnostics[name]['borrowed'],(name,x)
            errors[name]=x
        else:
            assert x==y,(label,kind,name)
    checks=0
    counts=['-']*3
    if label.endswith('normal'):
        for c in evidence.oracle.ORIGINAL:
            for src in ['direct','checkpoint']:
                cmd=[exe,'trace',kind,c['caller'],str(c['q']),str(c['left']),src]
                line=str(c['w'])+' '+' '.join(c['wire'])+'\n'
                assert json.loads(run(cmd,stdin=line).stdout)==c['expected']
                checks+=1
    else:
        counts=check_events(result.stderr.splitlines(),expected)
        assert counts[2]==(916 if label.endswith('swap') else 0),counts
    print(label,kind,len(cases),checks,counts,flush=True)
    return [label,kind,sha(exe),lean,len(cases),len(errors),checks,*counts]


def replay(pairs,stem,swap=False):
    ref=evidence.reference(WORK)
    rows=[]
    for arm,store in pairs:
        for mode in ['normal','events']:
            for kind in ['material','pair']:
                rows.append(verify(f'{arm}-{store}-{mode}',kind,ref))
    if swap:
        rows.append(verify(pairs[-1][0]+'-packed-swap','pair',ref))
    if stem!='dev':
        save(stem+'-tests','label ids binary oracle batches structural_errors traces accepted rejected event_errors',rows)


if __name__=='__main__':
    if 'dev' in sys.argv:
        replay([('dev','packed')],'dev',True)
    else:
        replay(BASE,'service',True)
