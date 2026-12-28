"""Instruction path check for the library's bounded SysV ABI."""
from triton import TritonContext, Instruction, MemoryAccess, ARCH, MODE, SOLVER_STATE
from elftools.elf.elffile import ELFFile
import capstone as cs
import time, sys, io
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')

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

def path(name,start,code,bits,limit,poly,alias):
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
    O=0x300000 if not alias else 0x100000
    D,S=0x100000,0x200008
    ret=var(S,'dest')
    saved={}
    for k in ('rax','rbx','rcx','rdx','rsi','rdi','rbp','r8','r9','r10','r11','r12','r13','r14','r15','rsp','cf','of','zf','sf','pf','af'):
        v=getattr(r,k)
        c.setConcreteRegisterValue(v,D if k=='rdi' else O if k=='rsi' else S if k=='rsp' else 0)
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
        left=term(lo(l),hi(h),False)[0]
        right=left if l is h else term(hi(l),lo(h),False)[0]
        return pair(bot,top+left+right)
    def plus(u,v):
        if "--whole" in sys.argv: return u+v
        bottom=lo(u)+lo(v)
        return pair(bottom,hi(u)+hi(v)+a.ite(a.bvult(bottom,lo(u)),b(1),b(0)))
    def assign(dst,v):
        c.assignSymbolicExpressionToRegister(c.newSymbolicExpression(v),dst)
    dest=base if alias else reg(r.rsi)
    if alias: assign(r.rsi,base)
    cap=reg(r.rdx)
    adapter=name in ('client','add_into')
    payload=pair(var(0x600000,'reslo'),var(0x600008,'reshi')) if name=='client' else x+y
    lens=a.ite(hi(payload)!=b(0),b(2),a.ite(lo(payload)!=b(0),b(1),b(0)))
    status=a.ite(a.bvugt(cap,b(2)),b(255),a.ite(a.bvugt(lens,cap),b(254),lens))
    wrote=set()
    calls=0
    expected={
      'client':lambda:status,'add_into':lambda:status,
      'vlen':lambda:a.ite(hi(x)!=b(0),b(2),a.ite(lo(x)!=b(0),b(1),b(0))),
      'vcmp':lambda:a.ite(a.bvult(x,y),b(0),a.ite(x==y,b(1),b(2))),
      'vadd':lambda:x+y,'vsub':lambda:x-y,'vmul':lambda:product(y,x),
      'poly':lambda:(plus(cut(y,cut(x,x)),plus(cut(z,x),w))
                     if '--expanded' in sys.argv else plus(cut(plus(cut(y,x),z),x),w)),
      'vmadd':lambda:plus(cut(x,y),z)
    }[name]()
    size={'client':0,'vlen':16,'poly':64,'vmadd':48}.get(name,32)
    pc=start
    checks=[]
    conditions=[]
    stack=set()
    seen=False
    def entails(pred):
        if not pred.isSymbolized(): return bool(pred.evaluate())
        test=a.lnot(pred)
        if conditions and c.getModel(test,True)[1]==SOLVER_STATE.UNSAT: return True
        if conditions: test=a.land(conditions+[test])
        return c.getModel(test,True)[1]==SOLVER_STATE.UNSAT
    for _ in range(256):
        ins=code[pc]
        op=ins.mnemonic
        if op not in ('call','movq','movdqa','movdqu','movups','punpcklqdq','ret','push','pop','mov','movabs','movzx','movsxd','movsx','or','and','xor','neg','not','add','adc','sbb','sub','test','cmp','lea','mul','imul','inc','dec','nop','shl','shr','bswap','xchg') and not op.startswith(('j','set','cmov')):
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
                    assert op in ('push','pop','ret','call')
                    ea=oldsp-b(8) if op in ('push','call') else oldsp
                if adapter and write and O<=addr and addr+m.getSize()<=O+16:
                    assert addr%8==0 and m.getSize() in (8,16)
                    checks.append(ea==dest+b(addr-O))
                    for idx in range((addr-O)//8,(addr-O+m.getSize())//8):
                        assert idx not in wrote
                        wrote.add(idx)
                elif D<=addr and addr+m.getSize()<=D+size:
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
        if op=='call':
            assert name=='client' and calls==0 and ins.operands[0].type==cs.x86.X86_OP_IMM
            calls+=1
            checks.extend([npc==b(poly),reg(r.rdi)==base,reg(r.rsp)==sp-b(32),
                           c.getMemoryAst(MemoryAccess(S-32,8))==b(fall)])
            # Summary of the separately checked poly at this resolved address.
            # Neither saved register slots nor data are writable by the worker.
            stack={addr for addr in stack if addr>S-32}
            for k in ('rcx','rsi','rdi','r8','r9','r10','r11','cf','of','zf','sf','pf','af','xmm0','xmm1','xmm2'):
                c.symbolizeRegister(getattr(r,k),'clobber_'+k)
            assign(r.rax,lo(payload))
            assign(r.rdx,hi(payload))
            assign(r.rsp,oldsp)
            pc=fall
            continue
        if op=='ret':
            if adapter:
                if name=='client':
                    checks.append(a.bvule(cap,b(2)) if calls else a.bvugt(cap,b(2)))
                for idx in (0,1):
                    live=a.lor([status==b(1),status==b(2)]) if idx==0 else status==b(2)
                    if idx in wrote:
                        checks.extend([live,c.getMemoryAst(MemoryAccess(O+8*idx,8))==
                                       (lo(payload) if idx==0 else hi(payload))])
                    else:
                        checks.append(a.lnot(live))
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

def verify(blob,name,limit=1500,alias=False):
    poly=extract(blob,'poly')[0]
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
        ms=path(name,start,code,bits,limit,poly,alias)
        if ms==None:
            todo.extend((bits+'0',bits+'1'))
        else:
            checked[bits]=ms
    return checked

if __name__=='__main__':
    failed=False
    for file in sys.argv[1:]:
        if file in ("--whole","--expanded"): continue
        blob=Path(file).read_bytes()
        symbols=ELFFile(io.BytesIO(blob)).get_section_by_name('.symtab')
        names=['vlen','vcmp','vadd','vsub','vmul','poly','client']
        for extra in ('vmadd','add_into'):
            if any(x['st_size'] for x in symbols.get_symbol_by_name(extra) or []):
                names.append(extra)
        for name in names:
            t=time.monotonic()
            try:
                verdict=verify(blob,name)
                if name=='add_into':
                    verdict=(verdict,verify(blob,name,alias=True))
            except Exception as e: failed=True; verdict=repr(e)
            print(file,name,verdict,round(time.monotonic()-t,4),flush=True)
    sys.exit(int(failed))
