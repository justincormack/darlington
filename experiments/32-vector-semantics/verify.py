"""Trusted scalar and lane composition, conditional on nominated loop state.
Each qword represents a source word, an intermediate byte operation, or a
multiset of modular summands. Refuse anything outside the stated fragment.
"""
from kit import *
from collections import Counter
sys.path.append(str(R.parent/'31-producer-evidence'))
from check import expr,query,U
import z3 as z

def vector(v,args):
    a,b,*rest=args
    if v=='vpxor':
        if a==b:return ['Z']*4
        def diff(l,r):
            assert type(l)==type(r)==int and abs(l-r)==1,'nonadjacent'
            return ('xor',min(l,r))
        return [diff(l,r) for l,r in zip(a,b)]
    if v=='vinserti128':
        j=rest[0]
        assert j in (0,1)
        return a[:2*j]+b[:2]+a[2*j+2:]
    if v=='vperm2i128':
        imm=rest[0]
        def half(n):
            j=(n&3)*2
            return ['Z']*2 if n&8 else (a+b)[j:j+2]
        return half(imm)+half(imm>>4)
    if v=='vpblendd':
        imm=rest[0]
        assert all(((imm>>(2*j))&3) in (0,3) for j in range(4))
        return [b[j] if (imm>>(2*j))&1 else a[j] for j in range(4)]
    if v=='vpermq':return [a[(b>>(2*j))&3] for j in range(4)]
    if v in ('vpunpcklqdq','vpunpckhqdq'):
        j=int(v=='vpunpckhqdq')
        return [a[j],b[j],a[j+2],b[j+2]]
    if v=='vpsrlw':
        assert b==4,'shift'
        return [('shr',x) for x in a]
    if v=='vpand':
        if a==['mask']*4:a,b=b,a
        assert b==['mask']*4,'mask'
        return [('hi',x[1]) if isinstance(x,tuple) and x[0]=='shr' else ('lo',x) for x in a]
    if v=='vpshufb':
        assert a==['lut']*4 and all(isinstance(j,tuple) and j[0] in ('lo','hi') for j in b),'lookup'
        return [('pc'+x[0],x[1]) for x in b]
    if v=='vpaddb':
        def combine(l,r):
            assert isinstance(l,tuple) and isinstance(r,tuple) and {l[0],r[0]}=={'pclo','pchi'} and l[1]==r[1],'nibbles'
            return ('bytecounts',l[1])
        return [combine(l,r) for l,r in zip(a,b)]
    if v=='vpsadbw':
        if a==['Z']*4:a,b=b,a
        assert b==['Z']*4 and all(isinstance(x,tuple) and x[0]=='bytecounts' for x in a),'sad input'
        return [Counter([x[1]]) for x in a]
    if v=='vpaddq':
        def count(y):
            if y=='Z':return Counter()
            assert isinstance(y,Counter)
            return y
        return [count(l)+count(r) for l,r in zip(a,b)]
    raise ValueError(v)

def verify(f,start,end,pair,h,cert=False):
    code,base,regions=decode(f)
    block=[p for j,p in code.items() if start<=j<=end]
    assert block[0].address==start and block[-1].address==end and start<end
    k=h['k']
    assert type(k)==int and 0<k<=256
    i,m,x=z.Ints('i m x')
    env=dict(i=i,m=m,x=x)
    pre=[i>=0,i%k==0,i+k<=m,m<=(131071 if pair else 8192),x>=0,x+8*(m+int(pair))<U]
    def need(c,note):
        if not z.is_true(z.simplify(c)) and query(pre+[z.Not(c)]):raise ValueError(note)
    def values(at):return {r:expr(s,dict(env,i=at))%U for r,s in h['regs'].items()}
    g=values(i)
    regs={}
    constants={'zero':'Z','lut':'lut','mask':'mask'}
    for r,s in h['const'].items():regs[r]=[constants[s]]*4
    acc=h['acc']
    assert acc and len(set(acc))==len(acc) and set(acc).isdisjoint(regs)
    expected=Counter()
    for r in acc:
        regs[r]=[Counter([(r,j)]) for j in range(4)]
        expected.update((r,j) for j in range(4))
    if h['carry'] is not None:
        r,j=h['carry']
        assert pair and r not in regs and j in range(4)
        regs[r]=[('unknown',t) for t in range(4)]
        regs[r][j]=0
    expected.update(('xor',t) if pair else t for t in range(k))
    reads=[]
    steps=[]
    edges=[]
    flags=None
    for p in block:
        mn=p.mnemonic
        ops=p.operands
        steps.append([p.address,mn,p.op_str.split(',')[0].strip()])
        assert not any(p.prefix) and p.addr_size==8
        def name(o):
            assert o.type==cs.CS_OP_REG
            return p.reg_name(o.reg)
        def scalar(o):
            if o.type==cs.CS_OP_IMM:return o.imm%U
            assert o.size==8
            return g[name(o)]
        def load(o):
            a=o.mem
            assert o.size==32 and not a.segment
            def part(q):return g[p.reg_name(q)] if q else 0
            val=(part(a.base)+part(a.index)*a.scale+a.disp)%U
            offset=val-x-8*i
            # A single legal concrete state nominates the displacement. Check universally.
            disp=z.simplify(z.substitute(offset,(x,z.IntVal(800)),(i,z.IntVal(0)),(m,z.IntVal(k)))).as_long()
            assert disp%8==0 and 0<=disp and disp+32<=8*(k+int(pair)),('extent',disp)
            need(offset==disp,'address')
            reads.append(disp//8)
            return list(range(disp//8,disp//8+4))
        def source(o):
            if o.type==cs.CS_OP_IMM:return o.imm
            if o.type==cs.CS_OP_MEM:return load(o)
            assert o.size==32 or (o.size==16 and mn=='vinserti128')
            return regs[name(o).replace('xmm','ymm')]
        if p.address==end:
            assert ops[0].type==cs.CS_OP_IMM and ops[0].imm==start and flags is not None
            a,b=flags
            cond={'jne':a!=b,'jb':a<b,'ja':a>b,'jae':a>=b,'jbe':a<=b}[mn]
            need(cond==(i+2*k<=m),'continuation')
        elif mn in ('add','sub','cmp'):
            a,b=map(scalar,ops)
            if mn=='cmp':flags=a,b
            else:
                assert ops[0].size==8
                g[name(ops[0])]=(a+b if mn=='add' else a-b)%U
                flags=g[name(ops[0])],0
                # Only zero flag is interpreted for arithmetic updates.
                if block[-1].mnemonic!='jne':flags=None
        elif mn=='nop':continue
        else:
            d=name(ops[0]).replace('xmm','ymm')
            assert d.startswith('ymm')
            if mn=='vpxor' and name(ops[1])==name(ops[2]):
                regs[d]=['Z']*4
                continue
            assert ops[0].size==32,'width'
            args=[source(o) for o in ops[1:]]
            if mn=='vmovdqu':
                assert ops[1].type==cs.CS_OP_MEM
                regs[d]=args[0]
            else:
                if mn=='vpsadbw':edges.append([p.address,name(ops[2] if args[0]==['Z']*4 else ops[1])])
                regs[d]=vector(mn,args)
    for r,val in values(i+k).items():need(g[r]==val,'progress '+r)
    for r,s in h['const'].items():assert regs[r]==[constants[s]]*4,'live constant'
    if h['carry'] is not None:
        r,j=h['carry']
        assert regs[r][j]==k,'carry'
    got=Counter()
    for r in acc:
        for terms in regs[r]:
            assert isinstance(terms,Counter)
            got.update(terms)
    assert expected==got,'contribution multiset'
    if cert:
        assert steps==h['steps'],'trace'
        assert edges==h['edges'],'edges'
    return dict(steps=steps,edges=edges,reads=reads,terms=len(got))
