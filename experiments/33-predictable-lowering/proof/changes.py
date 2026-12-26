"""Post-release diagnostic on base, allocation and predicate changes."""
from deliver import *
import sample
from probes import deepcopy
def candidates(k,obs,even=False):
    x=[]
    u=330159
    for _ in range(75):
        u^=u<<13 & (2**64-1)
        u^=u>>7
        u^=u<<17 & (2**64-1)
        x.append(u)
    if even:
        y=[w for w in x if not w%2]
        assert obs['output']==[len(y),sum(y)%2**64,*y]
        # Reuse common ABI check, with canonical output substituted after validation.
        z=[w for w in x if w%2]
        sample.check(k,dict(obs,output=[len(z),sum(z)%2**64,*z]))
    else:sample.check(k,obs)
    states=obs['states']
    step=1 if k[0]=='T' else 4
    assert len(states)==(74 if step==1 else 18)
    def infer(name,values):
        regs=[r for r in states[0] if r!='ymm' and [s[r] for s in states]==values]
        return {name:regs}
    idx=[i*step+int(k[0]!='C') for i in range(len(states))]
    result=infer('cursor',idx)
    if k[0]=='T':
        result.update(infer('carry',[x[i-1] for i in idx]))
        result.update(infer('sum',[sum((x[j]^x[j+1]).bit_count() for j in range(i-1)) for i in idx]))
    else:
        if k[0]=='C':
            prefix=[sum(w%2!=even for w in x[:i]) for i in idx]
            result.update(infer('count',prefix))
            sums=[sum(w for w in x[:i] if w%2!=even) for i in idx]
        else:sums=[sum(w.bit_count() for w in x[1:i]) for i in idx]
        result['sum']=['ymm'+str(j) for j in range(16) if all(
            sum(st['ymm'][j])%2**64==v%2**64 for st,v in zip(states,sums))]
    return result
def valid(table,complement):
    if len(table)!=128:return False
    for m in range(16):
        row=table[8*m:8*m+8]
        expect=[2*i+j for i in range(4) if bool(m&(1<<i))!=complement for j in (0,1)]
        if [v%8 for v in row[:len(expect)]]!=expect:return False
    return True
def extra(k,rows,rg):
    if k[0]=='C':
        tables=[bytes.fromhex(t[1]) for _,_,m,s,_,t in rows if m=='lea' and t]
        return [comp for table in tables for comp in [True,False] if valid(table,comp)]
    if k[0]=='T':
        return [[m,s] for a,i,m,s,*_ in rows if a]
    return step(k,rows,rg)
def run(k,suffix,p,collect):
    even=suffix=='even'
    stem=('D'+k[1] if even else k)+('allocRb' if suffix=='alloc' else 'baseR3')
    f=file(k,p).parents[1]/stem/f'{p}.so'
    base=read('cases/'+k)
    t=time.monotonic()
    _,rows=decode(f)
    rg=region(k,rows)
    detail=extra(k,rows,rg)
    proof=None
    if k[0]=='B':
        proof=theorem(detail)
        q=W/(stem+'.lean')
        q.write_text(proof)
        assert not lean(q)
    prior=base['decoded'][int(p>0)][1]
    record=dict(link=h(f),sameFile=h(f)==base['stamp']['links'][int(p>0)],
        sameListing=norm(rows)==norm(prior),samePremises=not even,
        priorRegion=base['region'],region=rg,detail=detail,proof=proof)
    check=time.monotonic()-t
    if suffix=='base':
        trace=read('trace/'+k+str(p))
    elif collect:
        t=time.monotonic()
        out=output('gdb','-q','-nx','-batch','-ex','source sample.py','--args',W/'sample',f,k,
            cwd=R,env=dict(os.environ,OBS33=json.dumps([k,rg[0]])),timeout=20)
        obs,=[json.loads(s[6:]) for s in out.splitlines() if s.startswith('OBS33 ')]
        trace=dict(link=h(f),obs=obs,wall=time.monotonic()-t)
    name='changes/'+stem+str(p)
    if not collect:trace=read(name)['trace']
    assert trace['link']==h(f)
    t=time.monotonic()
    record['roles']=candidates(k,trace['obs'],even)
    infer=time.monotonic()-t
    if collect:write(name,dict(trace=trace,record=record,check=check,infer=infer))
    else:assert read(name)['record']==record
    print(stem,p,record['sameListing'],detail,record['roles'],flush=True)
if __name__=='__main__':
    model()
    output('gcc','-O1','-g','-no-pie',R/'sample.c','-ldl','-o',W/'sample')
    for suffix in sys.argv[2:]:
        for k in keys:
            if suffix=='even' and k[0]!='C':continue
            for p in [0,32]:run(k,suffix,p,sys.argv[1]=='collect')
