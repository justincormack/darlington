"""Scalar x86-64 fragment. A cut is a simultaneous assertion, never a trusted hint."""
import ast,copy,sys,json,time,hashlib
import capstone as cs
from elftools.elf.elffile import ELFFile
import z3 as z
if not __debug__:raise RuntimeError("enable Python assertions")
U=1<<64
REGS='rax rbx rcx rdx rsi rdi rbp r8 r9 r10 r11 r12 r13 r14 r15'.split()
SAVED='rbx rbp r12 r13 r14 r15'.split()
def canon(r):
    if r.startswith('e'):r='r'+r[1:]
    if r.endswith('d'):r=r[:-1]
    assert r in REGS,r
    return r

def decode(path):
    with open(path,'rb') as f:
        elf=ELFFile(f)
        sym,=elf.get_section_by_name('.symtab').get_symbol_by_name('worker')
        sec=elf.get_section(sym['st_shndx'])
        a=sym['st_value']
        b=a-sec['sh_addr']
        raw=sec.data()[b:b+sym['st_size']]
    dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    code={p.address:p for p in dis.disasm(raw,0)}
    assert code and sum(p.size for p in code.values())==sym['st_size']
    for p in code.values():
        assert not any(p.prefix) and p.addr_size==8 or p.mnemonic=='nop',p.mnemonic
    return code

def edges(p):
    if p.mnemonic.startswith('j'):
        assert p.operands[0].type==cs.CS_OP_IMM
        yield p.operands[0].imm
    if p.mnemonic not in ('ret','jmp'):yield p.address+p.size

def locate(code):
    return sorted({j for a,p in code.items() for j in edges(p) if j<=a})

def expr(s,env):
    def visit(t):
        if isinstance(t,ast.Name):return env[t.id]
        if isinstance(t,ast.Constant) and type(t.value)==int:return t.value
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.USub):return -visit(t.operand)
        assert isinstance(t,ast.BinOp),s
        a,b=visit(t.left),visit(t.right)
        if isinstance(t.op,ast.Add):return a+b
        if isinstance(t.op,ast.Sub):return a-b
        if isinstance(t.op,ast.Mult) and (isinstance(a,int) or isinstance(b,int)):return a*b
        assert type(b)==int and b>0,s
        if isinstance(t.op,ast.FloorDiv):return div(a,b)
        if isinstance(t.op,ast.Mod):return a%b
        raise ValueError(s)
    return visit(ast.parse(s.strip(),mode='eval').body)
def div(a,b):return a//b if isinstance(a,int) else a/b
def both(a,b):return a and b if type(a)==type(b)==bool else z.And(a,b)
def either(a,b):return a or b if type(a)==type(b)==bool else z.Or(a,b)
def neg(a):return not a if type(a)==bool else z.Not(a)
def same(a,b):
    if isinstance(a,tuple) or isinstance(b,tuple):
        if not (type(a)==type(b)==tuple and a[0]==b[0] and len(a)==len(b)):return False
        return z.And(*[same(u,v) for u,v in zip(a[1:],b[1:])])
    return a==b
def query(pred):
    q=z.Solver()
    q.set(timeout=1200)
    q.add(*pred)
    r=q.check()
    if r==z.unknown:raise ValueError('solver '+q.reason_unknown())
    return r==z.sat
def truth(v):
    return v if type(v)==bool else z.is_true(z.simplify(v))

class State:
    def __init__(self,op,n,x,y,i=0):
        self.sym=not isinstance(n,int)
        self.op=op
        self.n,self.x,self.y,self.i=n,x,y,i
        self.m=n if op=='bitmap' else (z.If(n==0,0,n-1) if self.sym else max(0,n-1))
        self.pc=0
        self.r={}
        self.stack=[]
        self.zero=self.cf=None
        self.cond=[]
        self.stored=-1
        self.count=0
        self.tests=[]
        self.prefix=z.Function('S',z.IntSort(),z.IntSort()) if self.sym else lambda j:17*j+j//3
        if self.sym:
            self.cond=[n>=0,n<=(8192 if op=='bitmap' else 131072),x>=0,x+8*n<U,
                       y>=0,y+4*(n+1)<U,self.prefix(0)==0]
        for r in SAVED:self.r[r]=self.saved(r)
        self.r.update(rdi=x,rsi=n)
        if op=='bitmap':self.r['rdx']=y
    def saved(self,r):return z.Int('orig_'+r) if self.sym else U-100-REGS.index(r)
    def env(self):return dict(x=self.x,y=self.y,n=self.n,m=self.m,i=self.i)
    def need(self,claim,what):
        if self.sym:self.tests.append((self.pc,what))
        if not truth(claim) and (not self.sym or query(self.cond+[neg(claim)])):
            raise ValueError(f'@{self.pc} {what}')
    def addr(self,p,a):
        assert not a.mem.segment
        def reg(k):return self.r[canon(p.reg_name(k))] if k else 0
        return (reg(a.mem.base)+reg(a.mem.index)*a.mem.scale+a.mem.disp)%U
    def run(self,p):
        mn=p.mnemonic
        ops=p.operands
        self.pc=p.address
        def name(a):
            assert a.type==cs.CS_OP_REG and a.size in [4,8]
            return canon(p.reg_name(a.reg))
        def val(a):
            if a.type==cs.CS_OP_IMM:return a.imm%(1<<(8*a.size))
            if a.type==cs.CS_OP_REG:
                v=self.r[name(a)]
                if a.size==8:return v
                return v%(1<<32)
            assert a.type==cs.CS_OP_MEM and a.size==8
            off=self.addr(p,a)-self.x
            self.need(both(off%8==0,both(off>=0,off<8*self.n)),'input extent')
            return ('word',div(off,8))
        def put(a,v):
            if a.type==cs.CS_OP_MEM:
                assert self.op=='bitmap' and a.size==4
                j=self.stored+1
                self.need(both(j<=self.n,self.addr(p,a)==self.y+4*j),'next output slot')
                self.need(v%(1<<32)==self.prefix(j),'stored prefix')
                self.stored=j
            else:
                if isinstance(v,tuple):assert a.size==8
                else:v=v%(1<<(8*a.size))
                self.r[name(a)]=v
        end=p.address+p.size
        if mn=='ret':
            assert not ops
            return [(None,True)]
        if mn.startswith('j'):
            t,*_=edges(p)
            if mn=='jmp':return [(t,True)]
            f={'jne':lambda:neg(self.zero),'je':lambda:self.zero,'jb':lambda:self.cf,
               'jae':lambda:neg(self.cf),'ja':lambda:neg(either(self.cf,self.zero)),
               'jbe':lambda:either(self.cf,self.zero)}[mn]()
            assert f is not None
            return [(t,f),(end,neg(f))]
        if mn=='nop':return [(end,True)]
        a=ops[0]
        b=ops[1] if len(ops)>1 else None
        mod=1<<(8*a.size)
        if mn in ('mov','movabs'):put(a,val(b))
        elif mn=='lea':put(a,self.addr(p,b))
        elif mn=='push':
            assert name(a) in SAVED and a.size==8 and len(self.stack)<512
            self.stack.append(val(a))
        elif mn=='pop':
            assert a.size==8
            put(a,self.stack.pop())
        elif mn=='xor':
            if a.type==b.type==cs.CS_OP_REG and name(a)==name(b):
                put(a,0)
                self.zero=True
            else:
                l,r=val(a),val(b)
                assert a.size==8 and l[0]==r[0]=='word'
                put(a,('xor',l[1],r[1]))
                self.zero=None
            self.cf=False
        elif mn=='popcnt':
            assert a.size==8
            w=val(b)
            j=self.i
            self.need(j<self.m,'remaining work')
            if self.op=='pair':
                assert w[0]=='xor'
                l,r=w[1:]
                self.need(either(both(l==j,r==j+1),both(r==j,l==j+1)),'next adjacent words')
            else:self.need(same(w,('word',j)),'next bitmap word')
            v=self.prefix(j+1)-self.prefix(j)
            if self.sym:self.cond.extend([v>=0,v<=64])
            self.i+=1
            self.count+=1
            put(a,v)
            self.cf=False
            self.zero=v==0
        else:
            l=val(a)
            r=val(b) if b else 1
            assert not isinstance(l,tuple) and not isinstance(r,tuple)
            if mn in ('add','inc'):
                v=(l+r)%mod
                if mn=='add':self.cf=l+r>=mod
            elif mn in ('sub','dec','cmp'):
                v=(l-r)%mod
                if mn!='dec':self.cf=l<r
            elif mn in ('and','test'):
                if a.type==b.type==cs.CS_OP_REG and name(a)==name(b):v=l
                else:
                    assert isinstance(r,int)
                    if (r+1)&r==0:v=l%(r+1)
                    else:
                        step=mod-r
                        assert step&(step-1)==0
                        v=l-l%step
                self.cf=False
            elif mn in ('shr','shl'):
                assert isinstance(r,int) and 0<r<8*a.size
                v=div(l,2**r) if mn=='shr' else (l*2**r)%mod
                self.cf=None
            else:raise ValueError('unsupported '+mn)
            self.zero=v==0
            if mn not in ('cmp','test'):put(a,v)
        return [(end,True)]

def clauses(s,h):
    k=h['k']
    assert type(k)==int and k>0 and h.keys()<=set('k regs stack where'.split())
    yield s.i>=0,'progress'
    yield s.i+k<=s.m,'block fits'
    for e in h.get('where',[]):yield expr(e,s.env())==0,e
    if s.op=='bitmap':yield s.stored==s.i,'stored through i'
    stack=h.get('stack',[])
    assert set(stack)<=set(SAVED) and len(s.stack)==len(stack)
    for a,r in zip(s.stack,stack):yield a==s.saved(r),'stack '+r
    regs=h['regs']
    assert set(regs)<=set(REGS)
    for r in SAVED:
        if r not in regs and r not in stack:yield s.r[r]==s.saved(r),'saved '+r
    parts=[]
    for r,e in regs.items():
        v=s.r[r]
        if e=='sum':parts.append(v)
        elif e=='word':
            yield s.op=='pair','pair carry'
            yield same(v,('word',s.i)),r+' carry'
        else:yield same(v,expr(e,s.env())%U),r+'='+e
    if parts:yield sum(parts)%U==s.prefix(s.i),'prefix sum'

def prove(code,op,headers,log):
    assert op in ['pair','bitmap']
    cuts={int(a):h for a,h in headers.items()}
    assert len(cuts)==len(headers)
    assert set(cuts)==set(locate(code))
    reached=set()
    for start in [None,*cuts]:
        n,x,y,i=z.Ints('n x y i')
        s=State(op,n,x,y,i if start is not None else 0)
        if start is not None:
            h=cuts[start]
            s.stack=[s.saved(r) for r in h.get('stack',[])]
            s.r={r:s.saved(r) for r in SAVED if r not in h.get('stack',[])}
            for r,e in h['regs'].items():
                if e=='word':s.r[r]=('word',i)
                elif e=='sum':
                    v=z.Int('part_'+r)
                    s.r[r]=v
                    s.cond.extend([v>=0,v<U])
                else:s.r[r]=expr(e,s.env())%U
            s.stored=i
            s.cond.extend([s.prefix(i)>=0,s.prefix(i)<=64*i])
            s.cond.extend(c for c,_ in clauses(s,h))
            if not query(s.cond):raise ValueError('empty invariant')
        def walk(s,at,path):
            assert at not in path,'uncut cycle'
            path=path+[at]
            for dest,taken in s.run(code[at]):
                if not truth(taken) and not query(s.cond+[taken]):continue
                child=copy.copy(s)
                child.r=s.r.copy()
                child.stack=s.stack.copy()
                child.cond=s.cond+[taken]
                if dest in cuts or dest is None:
                    if start is not None:
                        child.need(child.count==cuts[start]['k'] if dest==start else child.count>=cuts[start]['k'],'exact progress')
                    if dest is None:
                        child.need(child.i==child.m,'coverage')
                        if op=='pair':child.need(child.r['rax']==child.prefix(child.m),'return')
                        else:child.need(child.stored==child.m,'last store')
                        assert not child.stack
                        for r in SAVED:child.need(child.r[r]==child.saved(r),'restore '+r)
                    else:
                        reached.add(dest)
                        for c,what in clauses(child,cuts[dest]):child.need(c,what)
                    log.append([start,path,dest,child.count])
                else:walk(child,dest,path)
        # Entry itself may be a loop head only after a checked zero-step handoff.
        assert 0 not in cuts
        try:walk(s,0 if start is None else start,[])
        finally:log.append([start,s.tests])
    assert reached==set(cuts)

def validate(code,op,h):
    log=[]
    try:
        prove(code,op,h,log)
        return dict(ok=True,log=log)
    except Exception as err:
        return dict(ok=False,reason=type(err).__name__+': '+str(err),log=log)
if __name__=='__main__':
    code=decode(sys.argv[1])
    print(json.dumps(validate(code,sys.argv[2],json.load(open(sys.argv[3]))),indent=1))
