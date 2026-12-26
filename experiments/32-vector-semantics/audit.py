"""Offline bindings and agreement between trusted replay and projected conclusions."""
from probe import *

def groups():
    for k,h in maps.items():
        a,b=cli.read(D/'regions.json')[k][:2]
        table=next(r for r,v in h['const'].items() if v=='lut')
        for p in (0,32):
            f=path(k,p)
            # Scope guard for these applications. No permutation of a table tag.
            for i,ins in decode(f)[0].items():
                if a<=i<=b:
                    for j,o in enumerate(ins.operands):
                        if o.type==cs.CS_OP_REG and ins.reg_name(o.reg).replace('xmm','ymm')==table:
                            assert (j,ins.mnemonic)==(1,'vpshufb')
            t=verify(f,a,b,True,h)
            def bad(**changes):
                assert not check(f,a,b,True,{**h,**t,**changes},True)['ok']
            bad(steps=t['steps'][1:])
            bad(carry=[h['carry'][0],2])
            bad(acc=h['acc'][1:])
            bad(edges=t['edges'][1:])
            regs=dict(h['regs'])
            regs.pop('rax')
            bad(regs=regs)
            r,=[v for v in cli.read(D/'lean-public.json.gz') if v['key']==k and v['pad']==p]
            c=r['certificate']
            assert c['image']['binary']==sha(f.read_bytes())
            assert c['image']['start']==a and c['image']['stop']==b
            assert [f'ymm{d}' for d,_ in c['derivation']['out']]==h['acc']
            assert [f"ymm{c['derivation']['carry']}",3]==h['carry']
            for j in range(1,4):
                proposal=json.loads(cli.read(D/f'jobs/V{j}-public.json.gz')['watched']['answer.json'])[k]
                assert sorted(proposal['acc'])==h['acc'] and proposal['carry']==h['carry']
                assert all(proposal['const'][v]==w for v,w in h['const'].items())
                verify(f,a,b,True,proposal,True)
    print('20 binding controls, table scope and 12 V applications')
def inputs():
    for stage,keys in cli.read(D/'stages.json').items():
        for p in (D/'jobs').glob('*-'+stage+'.json.gz'):
            r=cli.read(p)
            for k in keys:
                f='[\n'+',\n'.join(json.dumps(x) for x in listing(path(k)))+'\n]\n'
                assert sha(f.encode())==r['initial'][k+'.json']
                def block(pad):
                    a,b,_=cli.read(D/'regions.json')[k]
                    return [(i,m,(s.split('[rip')[0]+s.split(';')[-1] if '[rip' in s else s))
                            for i,m,s in listing(path(k,pad)) if (a<=i<=b if a<b else (a<=i<=391 or 96<=i<=b))]
                assert block(0)==block(32)
        for q in cli.read(D/f'lean-{stage}.json.gz'):
            assert sha(path(q['key'],q['pad']).read_bytes())==q['sha']
    print('proposals bound to decoded packets and placements')
if __name__=='__main__':
    assert __debug__
    inputs()
    groups()
