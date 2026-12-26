"""Negative controls, including correct code paired with false assertions."""
from native import run_test
from score import *
import copy
def checks():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    exe=W/'fault-harness'
    sp.run(['gcc','-O3','-march=x86-64-v3','native.c','probe.S','-ldl','-o',exe],check=True)
    rows={}
    for key,k,a,b in [
        ('first','base','mov rdx,[rdi]','mov rdx,[rdi+8]'),
        ('carry','base','mov rdx,rcx','mov rdx,[rdi]'),
        ('boundary','dev','mov rcx,[rdi]','mov rcx,[rdi+8]'),
        ('read','base','mov rcx,[rdi+8]','mov rcx,[rdi+16]'),
        ('store','index','mov [rdx+4],eax','mov [rdx],eax'),
        ('abi','base',' ret',' xor ebx,ebx\n ret'),
        ('equivalent','base','add rdi,8','lea rdi,[rdi+8]'),
        ('renamed','base','rcx','r10')]:
        operation='bitmap' if k=='index' else 'pair'
        path=W/(key+'.S')
        path.write_text((R/'src'/(k+'.S')).read_text().replace(a,b))
        source=build(key,path)
        v=trial(decode(W/k/'0.so'),operation,[])
        h=v['headers']
        if key=='renamed':h=trial(decode(W/key/'0.so'),operation,[])['headers']
        out=[]
        for p in (0,32):
            so=W/key/f'{p}.so'
            code=decode(so)
            # Adjust the address if an instruction length changed.
            entry,=locate(code)
            val=validate(code,operation,{str(entry):next(iter(h.values()))})
            native=run_test(exe,operation,so)
            assert (native['status']==0)==val['ok']==(key in ('renamed','equivalent')),key
            out.append(dict(native=native,proof=val))
        rows[key]=dict(source=source,rows=out)
    good=index('auto.json.gz')
    for name,k,r,e in [('scale','H3','r8','(m-i)//4'),('stale','H3','r8',None),
                       ('missing','H2','rsi',None),('swapped','H2','rdx','x+8*i'),
                       ('empty','H2','where',['1']),('wrong initial','H2','rax','1')]:
        h=copy.deepcopy(good[k]['C']['headers'])
        regs=h['32']['regs']
        if r=='where':h['32'][r]=e
        elif e is None:
            old=regs.pop(r)
            if name=='stale':regs['r11']=old
        else:
            if name=='swapped':regs['rdi']=regs[r]
            regs[r]=e
        bad=pair(k,'map',h)
        assert not any(x['ok'] for x in bad['batch'])
        rows[name]=bad
    return rows
if __name__=='__main__':
    out=checks()
    for k,a in out.items():print(k,a['rows'][0]['native']['status'] if 'rows' in a else a['batch'][0]['reason'])
    if 'write' in sys.argv:cli.write(D/'faults.json.gz',out)
