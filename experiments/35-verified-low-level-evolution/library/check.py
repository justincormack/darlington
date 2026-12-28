"""Instruction path check for the library's bounded leaf ABI. Requires assertions."""
from triton import TritonContext, Instruction, MemoryAccess, ARCH, MODE, SOLVER_STATE
from elftools.elf.elffile import ELFFile
import capstone as cs
import hashlib, json, time, sys, io
from pathlib import Path

def extract(blob,name):
    elf=ELFFile(io.BytesIO(blob))
    assert elf.header.e_type=='ET_EXEC' and elf.header.e_machine=='EM_X86_64'
    (sym,)=elf.get_section_by_name('.symtab').get_symbol_by_name(name)
    start,n=sym['st_value'],sym['st_size']
    (off,)=elf.address_offsets(start,n)
    assert any(seg['p_type']=='PT_LOAD' and seg['p_flags']&1 and
               seg['p_vaddr']<=start and start+n<=seg['p_vaddr']+seg['p_filesz']
               for seg in elf.iter_segments())
    return start,blob[off:off+n]

def path(name,start,code,bits,limit):
    c=TritonContext(ARCH.X86_64)
    c.setMode(MODE.AST_OPTIMIZATIONS,True)
    c.setMode(MODE.CONSTANT_FOLDING,True)
    c.setSolverTimeout(limit)
    a=c.getAstContext()
    r=c.registers
    reg=c.getRegisterAst
    b=lambda n:a.bv(n,64)
    def pair(l,h): return a.concat([h,l])
    def lo(x): return a.extract(63,0,x)
    def hi(x): return a.extract(127,64,x)
    def product(x,y):
        w=a.zx(64,lo(x))*a.zx(64,lo(y))
        return pair(lo(w),hi(w)+lo(x)*hi(y)+hi(x)*lo(y))
    def var(addr,k):
        m=MemoryAccess(addr,8)
        c.symbolizeMemory(m,k)
        return c.getMemoryAst(m)
    D,S=0x100000,0x200008
    ret=var(S,'dest')
    saved={}
    for k in ('rax','rbx','rcx','rdx','rsi','rdi','rbp','r8','r9','r10','r11','r12','r13','r14','r15','rsp','cf','of','zf','sf','pf','af'):
        v=getattr(r,k)
        c.setConcreteRegisterValue(v,D if k=='rdi' else S if k=='rsp' else 0)
        c.symbolizeRegister(v,k)
        if k in ('rbx','rbp','r12','r13','r14','r15'):
            saved[k]=reg(v)
    base,sp=reg(r.rdi),reg(r.rsp)
    data=[var(D+8*i,'v'+str(i)) for i in range(8)]
    x,y,z,w=[pair(*data[i:i+2]) for i in range(0,8,2)]
    # Cut each nonlinear term. The six products are arbitrary unless
    # a multiplication by 0 or 1 is forced by the path.
    terms=[]
    def cut(l,h):
        def term(u,v,wide):
            offset=0x500000+16*len(terms)
            low=var(offset,'l'+str(len(terms)))
            high=var(offset+8,'h'+str(len(terms))) if wide else None
            terms.append((u,v,low,high))
            return low,high
        bot,top=term(lo(l),lo(h),True)
        return pair(bot,top+term(lo(l),hi(h),False)[0]+term(hi(l),lo(h),False)[0])
    def assign(dst,v):
        c.assignSymbolicExpressionToRegister(c.newSymbolicExpression(v),dst)
    expected={
      'vlen':lambda:a.ite(hi(x)!=b(0),b(2),a.ite(lo(x)!=b(0),b(1),b(0))),
      'vcmp':lambda:a.ite(a.bvult(x,y),b(0),a.ite(x==y,b(1),b(2))),
      'vadd':lambda:x+y,'vsub':lambda:x-y,'vmul':lambda:product(y,x),
      'poly':lambda:cut(cut(y,x)+z,x)+w,
      'vmadd':lambda:cut(x,y)+z
    }[name]()
    size={'vlen':16,'poly':64,'vmadd':48}.get(name,32)
    pc=start
    checks=[]
    conditions=[]
    stack=set()
    seen=False
    def entails(pred):
        if not pred.isSymbolized(): return bool(pred.evaluate())
        test=a.lnot(pred)
        if conditions: test=a.land(conditions+[test])
        return c.getModel(test,True)[1]==SOLVER_STATE.UNSAT
    for _ in range(256):
        ins=code[pc]
        op=ins.mnemonic
        if op not in ('ret','push','pop','mov','movabs','movzx','movsxd','movsx','or','and','xor','neg','not','add','adc','sbb','sub','test','cmp','lea','mul','imul','inc','dec','nop','shl','shr','bswap','xchg') and not op.startswith(('j','set','cmov')):
            raise ValueError(str(ins))
        oldsp=reg(r.rsp)
        replacement=None
        if terms and op in ('mul','imul'):
            seen=True
            def operand(o):
                assert o.size==8
                if o.type==cs.x86.X86_OP_REG:
                    return reg(getattr(r,ins.reg_name(o.reg)))
                assert o.type==cs.x86.X86_OP_MEM and ins.reg_name(o.mem.base)=='rdi'
                assert not o.mem.index and o.mem.disp in range(0,64,8)
                assert entails(reg(r.rdi)==base)
                return data[o.mem.disp//8]
            if op=='mul':
                assert len(ins.operands)==1
                dst=r.rax
            else:
                assert len(ins.operands)==2
                dst=getattr(r,ins.reg_name(ins.operands[0].reg))
            u,v=reg(dst),operand(ins.operands[-1])
            for l,h,low,high in terms:
                if op=='mul' and high is None: continue
                if entails(a.lor([a.land([u==l,v==h]),a.land([u==h,v==l])])):
                    replacement=(dst,low,high)
                    break
            if not replacement: raise ValueError('unmatched operands '+str(ins))
        i=Instruction(pc,bytes(ins.bytes))
        assert c.processing(i)==0 and i.getSize()==ins.size
        if replacement:
            assign(dst,low)
            if op=='mul': assign(r.rdx,high)
        for write,accesses in [(True,i.getStoreAccess()),(False,i.getLoadAccess())]:
            for m,_v in accesses:
                addr=m.getAddress()
                ea=m.getLeaAst()
                if ea is None:
                    assert op in ('push','pop','ret')
                    ea=oldsp-b(8) if op=='push' else oldsp
                if D<=addr and addr+m.getSize()<=D+size:
                    assert not write
                    checks.append(ea==base+b(addr-D))
                else:
                    assert m.getSize()==8 and S-256<=addr<=S
                    checks.append(ea==sp-b(S-addr))
                    if write:
                        assert addr<S
                        stack.add(addr)
                    else:
                        assert addr in stack or (addr==S and op=='ret')
        npc=reg(r.rip)
        fall=pc+ins.size
        if op=='ret':
            checks.extend([npc==ret,reg(r.rsp)==sp+b(8)])
            checks.extend(reg(getattr(r,k))==v for k,v in saved.items())
            result=reg(r.rax) if expected.getBitvectorSize()==64 else pair(reg(r.rax),reg(r.rdx))
            if name=='poly' and not seen:
                checks.append(a.lor([a.land([x==a.bv(0,128),result==w]),
                                     a.land([x==a.bv(1,128),result==y+z+w])]))
            else:
                checks.append(result==expected)
            break
        if op.startswith('j'):
            assert ins.operands[0].type==cs.x86.X86_OP_IMM
            target=ins.operands[0].imm
            if op!='jmp':
                if len(conditions)==len(bits):
                    return
                checks.append(a.lor([npc==b(target),npc==b(fall)]))
                taken=bits[len(conditions)]=='1'
                conditions.append(npc!=b(fall) if taken else npc==b(fall))
                pc=target if taken else fall
                continue
            fall=target
        checks.append(npc==b(fall))
        pc=fall
    else: raise ValueError('step limit')
    failures=[a.lnot(v) for v in checks if v.isSymbolized()]
    assert all(v.evaluate() for v in checks if not v.isSymbolized())
    if not failures: return 0
    bad=a.lor(failures) if len(failures)>1 else failures[0]
    query=a.land(conditions+[bad]) if conditions else bad
    model,result,ms=c.getModel(query,True)
    if result!=SOLVER_STATE.UNSAT: raise ValueError((result,ms,str(model)[:160]))
    return ms

def verify(blob,name,limit=1500):
    start,text=extract(blob,name)
    dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    code={ins.address:ins for ins in dis.disasm(text,start)}
    assert sum(i.size for i in code.values())==len(text)
    todo=['']
    checked={}
    while todo:
        bits=todo.pop()
        assert len(bits)<16
        ms=path(name,start,code,bits,limit)
        if ms==None:
            todo.extend((bits+'0',bits+'1'))
        else:
            checked[bits]=ms
    return checked

if __name__=='__main__':
    failed=False
    for file in sys.argv[1:]:
        blob=Path(file).read_bytes()
        for name in ('vlen','vcmp','vadd','vsub','vmul','poly'):
            t=time.monotonic()
            try: verdict=verify(blob,name)
            except Exception as e: failed=True; verdict=repr(e)
            print(file,name,verdict,round(time.monotonic()-t,4),flush=True)
    sys.exit(int(failed))
