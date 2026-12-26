"""Propose simultaneous assertions by fitting a small library to concrete states."""
from check import *
from itertools import combinations

def live(code):
    uses={}
    defs={}
    for a,p in code.items():
        r,w=p.regs_access()
        def regs(seq):return {canon(p.reg_name(v)) for v in seq if p.reg_name(v) not in ('rflags','rsp','eflags')}
        uses[a]=regs(r)
        defs[a]=regs(w)
        if p.mnemonic=='xor' and p.operands[0].type==p.operands[1].type==cs.CS_OP_REG and p.operands[0].reg==p.operands[1].reg:uses[a]=set()
        if p.mnemonic=='nop':uses[a]=set()
    changed=True
    while changed:
        changed=False
        for a,p in reversed(code.items()):
            for e in edges(p):
                more=uses[e]-defs[a]-uses[a]
                if more:uses[a].update(more);changed=True
    return uses

def sample(code,op):
    samples={a:[] for a in locate(code)}
    for n in [*range(0,21),25,31,32,33,37,51,64,72]:
        s=State(op,n,10000+8*n,30000+16*n)
        at=0
        for _ in range(5000):
            if at in samples:samples[at].append((s.env(),s.r.copy(),s.stack.copy(),s.prefix(s.i)))
            dest,=[d for d,t in s.run(code[at]) if t]
            if dest is None:break
            at=dest
        else:raise ValueError('sample cap')
    return samples

def infer(code,op,facts,report):
    data=sample(code,op)
    uses=live(code)
    result={}
    for a,rows in data.items():
        back=min(b for b,p in code.items() if a in edges(p) and b>=a)
        k=sum(p.mnemonic=='popcnt' for b,p in code.items() if a<=b<=back)
        matched=[h for h in facts if h['k']==k]
        proposed=[e for h in matched for t in ('counter','carry','cleanup','other') for e in h.get(t,[])]
        report[str(a)]=rec={'k':k,'offered':proposed,'tested':0,'used':{},'unmapped':[]}
        if not rows:raise ValueError('no observations')
        stack=[next(r for r in SAVED if v==U-100-REGS.index(r)) for v in rows[0][2]]
        needed=sorted(uses[a])
        maps={}
        result[str(a)]={'k':k,'regs':maps,'stack':stack}
        if k>1 and all(v['i']%k==0 for v,_,_,_ in rows):result[str(a)]['where']=[f'i%{k}']
        for count in range(1,min(4,len(needed))+1):
            found=next((rs for rs in combinations(needed,count) if all(
                all(isinstance(d[r],int) for r in rs) and sum(d[r] for r in rs)%U==total
                for _,d,_,total in rows)),None)
            if found:
                maps.update(dict.fromkeys(found,'sum'))
                if 'sum' in proposed:rec['used']['sum']=list(found)
                break
        base=['word','x','y','n','m','i','m-i','n-i','i+1','x+8*i','y+4*i','y+4*i+4',
              'x+8*i+8','x+8*m','x+8*n','0','1']
        if k>1:
            base += [f'(m-i)//{k}',f'm%{k}',f'm-m%{k}',f'i//{k}',f'm-i-m%{k}']
        for e in dict.fromkeys(proposed+base):
            if e=='sum':continue
            try:
                expected=[('word',v['i']) if e=='word' else expr(e,v)%U for v,_,_,_ in rows]
            except Exception:
                rec['unmapped'].append(e)
                continue
            rec['tested']+=1
            for r in needed:
                if r not in maps and all(d[r]==value for (_,d,_,_),value in zip(rows,expected)):
                    maps[r]=e
                    if e in proposed:rec['used'].setdefault(e,[]).append(r)
            if set(maps)==set(needed) and rec['tested']>=len(set(proposed)-{'sum'}):break
        rec['missing']=sorted(set(needed)-set(maps))
        rec['unmapped']=sorted(set(proposed)-set(rec['used']))
    return result

def trial(code,op,facts):
    report={}
    headers={}
    try:
        headers=infer(code,op,facts,report)
        v=validate(code,op,headers)
    except Exception as err:v=dict(ok=False,reason=type(err).__name__+': '+str(err))
    return dict(headers=headers,report=report,**v)
if __name__=='__main__':
    print(json.dumps(trial(decode(sys.argv[1]),sys.argv[2],[]),indent=1))
