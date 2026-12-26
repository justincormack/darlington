from infer import *
from build import *
from copy import deepcopy
def run():
    log={}
    for k in ('base','dev','index'):
        op='bitmap' if k=='index' else 'pair'
        for p in (0,32):
            code=decode(W/k/f'{p}.so')
            t=time.perf_counter()
            a=trial(code,op,[])
            assert a['ok']
            log[f'{k}.{p}']=dict(seconds=time.perf_counter()-t,**a)
            if k=='dev':
                for field in ('rsi','i%2'):
                    h=deepcopy(a['headers'])
                    if field=='rsi':del h['23']['regs']['rsi']
                    else:del h['23']['where']
                    v=validate(code,op,h)
                    assert not v['ok']
                    log[f'omit-{field}']=v
    # Public E30 saved remainder. Ignoring RSI cannot distinguish these two exits.
    roles=json.loads((R.parent/'30-machine-code-correspondence/roles/roles.json').read_text())
    assert roles['4fe907.0']['roles']['rsi']=='n%4'
    log['old']=[(n,n//4,n%4) for n in (8,9)]
    # Independent pre-freeze review found TEST on a word tag silently cleared ZF.
    # This program incorrectly skips a transition when x[0] is zero.
    raw=bytes.fromhex('31c04883fe01722a4c8b074d85c074224883fe02721c4c334708f34d0fb8c04c01c04883c7084c8b0748ffce4883fe0273e4c3')
    dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    code={p.address:p for p in dis.disasm(raw,0)}
    h={"22":{"k":1,"regs":{"rax":"sum","rdi":"x+8*i","rsi":"n-i","r8":"word"}}}
    before=(R/'check.py').read_text().replace('            assert not isinstance(l,tuple) and not isinstance(r,tuple)','')
    ns={}
    exec(before,ns)
    log['fault-before']=ns['validate'](code,'pair',h)
    log['fault-after']=validate(code,'pair',h)
    assert log['fault-before']['ok'] and not log['fault-after']['ok']
    print({k:v.get('seconds',v.get('reason')) for k,v in log.items() if k!='old'})
    return log
if __name__=='__main__':
    d=run()
    if 'write' in sys.argv:(D/'pilot.json').write_text(json.dumps(d,indent=1)+'\n')
