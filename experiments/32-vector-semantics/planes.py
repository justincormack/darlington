"""Post-release diagnostic. Exhaust an independent column of the bit counter."""
from kit import *
import operator
def columns():
    out=[]
    for j in range(20):
        n=1<<j
        u=((1<<n)-1)<<n
        while n<1<<19:
            n*=2
            u|=u<<n
        out.append(u)
    return out
def reference(bits):
    v=bits[:4]+[0]
    for c in bits[4:]:
        for j in range(5):
            v[j],c=v[j]^c,v[j]&c
        assert c==0
    return v
def run(k,pad):
    a,b,_=cli.read(D/'regions.json')[k]
    pair=k[0]=='P'
    shift=8 if k=='P2' else 0
    planes,base={'P2':([0,1,2,3],'rdi'),'P4':([0,1,2,3],'rdi'),
        'Q1':([6,7,5,3],'r14'),'Q2':([0,1,2,3],'rax')}[k]
    bits=columns()
    v={'ymm'+str(n):bits[j] for j,n in enumerate(planes)}
    names=list(v)
    block=[ins for i,ins in decode(path(k,pad))[0].items() if a<=i<=b]
    loads=[]
    for j,ins in enumerate(block):
        m=ins.mnemonic
        if m=='vpsrlw':break
        def get(op):
            assert op.size==32
            if op.type==cs.CS_OP_REG:return v[ins.reg_name(op.reg)]
            assert op.type==cs.CS_OP_MEM and ins.reg_name(op.mem.base)==base and not op.mem.index and not op.mem.segment
            off=op.mem.disp+shift
            assert off>=0 and off+32<=512+8*pair
            loads.append(off)
            if m=='vmovdqa':assert (off-shift)%32==0 and k in ('P2','Q2')
            if pair:return ('mem',off)
            assert off%32==0
            return bits[4+off//32]
        d,*args=ins.operands
        assert d.type==cs.CS_OP_REG and d.size==32 and ins.addr_size==8
        r=ins.reg_name(d.reg)
        assert r not in ['ymm4']+{'P2':['ymm5','ymm6','ymm7'],'P4':['ymm5','ymm6','ymm7'],
                                  'Q1':['ymm0','ymm1','ymm2'],'Q2':['ymm13','ymm14','ymm15']}[k]
        args=list(map(get,args))
        if m in ('vmovdqa','vmovdqu'):v[r],=args
        elif m=='vpxor' and all(type(u)==tuple for u in args):
            l,h=sorted(z[1] for z in args)
            assert l%32==0 and h==l+8
            v[r]=bits[4+l//32]
        else:v[r]={'vpand':operator.and_,'vpor':operator.or_,'vpxor':operator.xor}[m](*args)
    high=ins.op_str.split(', ')[1]
    assert [v[n] for n in names+[high]]==reference(bits)
    # Low nibble survives the mask after the packed word shift, even across byte boundaries.
    for w in range(65536):
        assert ((w>>4)&0xf0f)==(w&0xf0f0)>>4
    for u in range(256):
        assert abs((4+(u&15).bit_count())-(4-(u>>4).bit_count()))==u.bit_count()
    mask,up,down={'Q1':(0,1,2),'Q2':(13,14,15)}.get(k,(5,6,7))
    temp=ins.op_str.split(', ')[0]
    assert temp!=high and {temp,high}.isdisjoint(names+['ymm4']+['ymm'+str(x) for x in [mask,up,down]])
    want=[f'vpsrlw {temp}, {high}, 4',f'vpand {high}, {high}, ymm{mask}',f'vpand {temp}, {temp}, ymm{mask}',
          f'vpshufb {high}, ymm{up}, {high}',f'vpshufb {temp}, ymm{down}, {temp}',
          f'vpsadbw {high}, {high}, {temp}',f'vpaddq ymm4, ymm4, {high}']
    actual=[i.mnemonic+' '+i.op_str for i in block[j:]]
    assert actual[:7]==want,actual
    if pair:
        c='rsi' if k=='P2' else 'esi'
        assert actual[7:]==['add rdi, 0x200',f'sub {c}, 0x40',f'cmp {c}, 0x40','jae 0x60'] and a==96
    return dict(ops=j,loads=loads,high=high,rest=[i.mnemonic+' '+i.op_str for i in block[j:]])
if __name__=='__main__':
    for k in sys.argv[1:]:
        for p in (0,32):
            t=time.perf_counter()
            try:r=run(k,p)
            except Exception as e:r=dict(open=repr(e))
            print(json.dumps(dict(key=k,p=p,wall=time.perf_counter()-t,sha=sha(path(k,p).read_bytes()),result=r)))
