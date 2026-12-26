"""Post-freeze diagnostic. Add one checked prelude rule to pair 1."""
from bindings import *

rule="""
    # Consecutive prelude from work, after the n>=8 test (entry is
    # conditional on the first full iteration fitting in the input).
    # floor((n-4)/4)+1 = floor(n/4), rounded down to an even number.
    # Verify both branches bypass the loop on the short paths. The pushes
    # agree with the saved-register premises. No extra role is inferred
    # from the name, caller or ID. Keep every existing iteration check.
    if k == 8 and supplied and supplied.get('roles',{}).get('r10') == 'floor((n-i)/8)*2':
        entries = [op for op in code if op.address < body[0].address]
        layout = ['mov r8, rsi','and r8, 0xfffffffffffffffc','je',
            'lea r9, [rsi - 4]', 'mov r10, r9','shr r10, 2',
            'vpxor xmm0, xmm0, xmm0','je','push r14','push rbx','inc r10',
            'and r10, 0xfffffffffffffffe','vpxor xmm2, xmm2, xmm2','xor ecx, ecx',
            'lea r11, [rip + ', 'xor eax, eax','vpxor xmm1, xmm1, xmm1','nop']
        if len(entries) == len(layout) and all(
            (op.mnemonic == 'je' and op.operands[0].imm > body[-1].address) if w == 'je' else
            (op.mnemonic+' '+op.op_str).startswith(w) if w.startswith('lea r11') else
            op.mnemonic=='nop' if w=='nop' else (op.mnemonic+' '+op.op_str)==w
            for op,w in zip(entries,layout)):
            STATE['r10'] = BLOCKS * 2
"""

def patch(j):
    s=read(archive(j,3))['watched']['checker.py']
    fun,point,state,b=('solve','    # A separate advancing address','d','Q') if j=='T1' else ('verify','    uses,defs=live(body)','initial','B')
    assert s.count(point)==1
    s=s.replace('def '+fun+'(path):','def '+fun+'(path,supplied):').replace('return '+fun+'(path)','return '+fun+'(path,hint)')
    return s.replace(point,rule.replace('STATE',state).replace('BLOCKS',b)+point)

def run():
    out={}
    base=sorted(roles)+sorted(faults)
    for j in ('T1','D1'):
        fixed=patch(j)
        gate="supplied and supplied.get('roles',{}).get('r10') == 'floor((n-i)/8)*2'"
        assert fixed.count(gate)==1
        short=[k for k in roles if k.startswith('MD')]
        for name,src,mode,keys in [
            ('given',fixed,'hint',base),
            ('inferred',fixed.replace(gate,'True'),'blind',base),
            ('wrong',
             fixed.replace("['r10'] = Q * 2","['r10'] = Q * 3").replace("['r10'] = B * 2","['r10'] = B * 3"),'hint',short),
            ('changed',fixed.replace("== 'floor((n-i)/8)*2'","== 'floor((n-i)/8)*3'"),'hint',short)]:
            a=check(src,mode,keys)
            out[j+'-'+name]=a
            print(j,name,round(a['wall'],3),[(k,r['result']['status'],r['result'].get('reason','')[:70]) for k,r in a['rows'].items() if k.startswith('MD') and k.endswith('.0')],
                'original ok',sum(positions(r['result'],k) for k,r in a['rows'].items() if k in roles),
                'bad accepted',[k for k,r in a['rows'].items() if k in faults and faults[k]['classification']=='bad' and r['result']['status']=='ok'])
    return out
if __name__=='__main__':
    d=run()
    f=D/'rescue.json.gz'
    if 'write' in sys.argv:write(f,d)
    if f.exists():
        for k,v in read(f).items():
            for i,r in v['rows'].items():assert d[k]['rows'][i]['binding']==r['binding']
