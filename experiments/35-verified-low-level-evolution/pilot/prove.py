"""Universal linked-code check, under the ISA and loader assumptions in assurance.md."""
from triton import ARCH, MODE, SOLVER_STATE, Instruction, MemoryAccess, TritonContext
from elftools.elf.elffile import ELFFile
import capstone as cs
from pathlib import Path
import io, sys, hashlib, time, json

# Disjoint representatives of symbolic bases. Every EA must be affine with the
# same offset for all valuations. No allocation follows from these constants.
D,S,T = 0x800000,0x100008,0x900000
SAVED = ['rbx','rbp','r12','r13','r14','r15']
HARD = {'call','push','pop','ret'}
allowed = HARD | set('add adc sub cmp mov movzx setb setae setne sbb xor or test jmp je jne jb ja nop'.split())

def decode(blob):
    elf=ELFFile(io.BytesIO(blob))
    assert elf.header.e_type=='ET_EXEC' and elf.header.e_machine=='EM_X86_64'
    roles={}
    code={}
    dis=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    for sym in elf.get_section_by_name('.symtab').iter_symbols():
        if not sym['st_size'] or sym['st_info'].type!='STT_FUNC':
            continue
        for suffix,role in [('sum35','entry'),('add35','add'),('len35','norm'),('norm35','norm')]:
            if sym.name.endswith(suffix):
                pc,size=sym['st_value'],sym['st_size']
                assert role not in roles
                roles[role]=pc
                (off,)=elf.address_offsets(pc,size)
                assert any(seg['p_type']=='PT_LOAD' and seg['p_flags']&1 and
                           seg['p_vaddr'] <= pc and pc+size<=seg['p_vaddr']+seg['p_filesz']
                           for seg in elf.iter_segments())
                for ins in dis.disasm(blob[off:off+size],pc):
                    assert ins.address==pc and pc not in code
                    assert ins.mnemonic in allowed, str(ins)
                    code[pc]=ins
                    pc+=ins.size
                assert pc==sym['st_value']+size
    assert set(roles)=={'entry','add','norm'}
    return code,roles

def path(code,roles,rust,role,branch):
    c=TritonContext(ARCH.X86_64)
    c.setMode(MODE.AST_OPTIMIZATIONS,True)
    c.setMode(MODE.CONSTANT_FOLDING,True)
    c.setSolverTimeout(10000)
    a=c.getAstContext()
    r=c.registers
    b=lambda n: a.bv(n%(1<<64),64)
    reg=c.getRegisterAst
    mem=lambda addr: c.getMemoryAst(MemoryAccess(addr,8))
    def var(addr,name,init=0):
        c.setConcreteMemoryValue(MemoryAccess(addr,8),init)
        c.symbolizeMemory(MemoryAccess(addr,8),name)
        return mem(addr)
    ret=var(S,'ret',T)
    old=[var(D+8*i,'d'+str(i)) for i in range(13)]
    for name in SAVED+['rax','rcx','rdi','rsi','rdx','rsp','r8','r9','r10','r11']:
        rr=getattr(r,name)
        c.setConcreteRegisterValue(rr, S if rr==r.rsp else D if rr==r.rdi else 0)
        c.symbolizeRegister(rr,name)
    for flag in ('cf','of','sf','pf','af','zf'):
        c.symbolizeRegister(getattr(r,flag),flag)
    base,sp=reg(r.rdi),reg(r.rsp)
    saved=[reg(getattr(r,k)) for k in SAVED]
    # Standalone helper scratch is the caller's allocated array, based at a
    # third symbolic pointer. Its contents are arbitrary for normalisation.
    U=0x500000
    block=S-40 if not rust else S-56
    init=set(range(D,D+104))|set(range(S,S+8))
    if role!='entry':
        block=U
        c.setConcreteRegisterValue(r.rsi,U)
        c.symbolizeRegister(r.rsi,'scratch')
        scratch=reg(r.rsi)
        if rust:
            if role=='add':
                c.assignSymbolicExpressionToRegister(c.newSymbolicExpression(base),r.rsi)
            c.assignSymbolicExpressionToRegister(c.newSymbolicExpression(scratch),r.rdi)
    else:
        scratch=sp+b(block-S)
    if role=='norm':
        words=[var(U+8*i,'u'+str(i)) for i in range(4)]
        init.update(range(U,U+32))
    else:
        total=a.zx(64,a.concat(old[3:6][::-1]))+a.zx(64,a.concat(old[6:9][::-1]))
        words=[a.extract(64*i+63,64*i,total) for i in range(4)]
    length=b(0)
    for i,w in enumerate(words):
        length=a.ite(w!=b(0),b(i+1),length)
    invalid=a.lor([a.bvugt(z,b(limit)) for z,limit in zip(old[:3],[3,3,4])])
    status=a.ite(invalid,b(255),a.ite(a.bvugt(length,old[2]),b(254),length))
    def writes(i):
        return a.land([a.bvule(status,b(4)),a.bvugt(status,b(i))])
    pc=roles[role]
    conditions=[]
    obligations=[]
    visited=[]
    seq=[]
    stores=[]
    returns=[]
    def require(term,desc):
        if term.isSymbolized():
            obligations.append((term,desc))
        elif not term.evaluate():
            raise AssertionError(desc)
    for _ in range(160):
        decoded=code[pc]
        visited.append(pc)
        op=decoded.mnemonic
        inst=Instruction(pc,bytes(decoded.bytes))
        oldsp=reg(r.rsp)
        assert c.processing(inst)==0, str(inst)
        assert inst.getSize()==decoded.size
        for iswrite,accesses in [(False,inst.getLoadAccess()),(True,inst.getStoreAccess())]:
            for loc,_ in accesses:
                addr=loc.getAddress()
                width=loc.getSize()
                assert width==8 and addr%8==0
                region=set(range(addr,addr+width))
                ea=loc.getLeaAst()
                if ea is None:
                    assert op in HARD
                    ea=oldsp-b(8) if op in ('call','push') else oldsp
                if D <= addr < D+104:
                    require(ea==base+b(addr-D),'data address')
                    if iswrite:
                        assert role=='entry' and addr>=D+72
                        stores.append((addr-D-72)//8)
                        require(writes(stores[-1]),'write limit')
                elif S-512 <= addr <= S:
                    require(ea==sp+b(addr-S),'stack address')
                    if iswrite:
                        assert addr<S and role=='entry'
                else:
                    assert role!='entry' and U<=addr<U+32
                    require(ea==scratch+b(addr-U),'scratch address')
                    if iswrite:
                        assert role=='add'
                if iswrite:
                    init.update(region)
                else:
                    assert region <= init, ('uninitialised',hex(addr),str(inst))
        npc=reg(r.rip)
        fall=pc+decoded.size
        if op=='ret':
            if returns:
                pc=returns.pop()
                require(npc==b(pc),'internal return')
                require(reg(r.rsp)==scratch,'helper stack')
                if len(seq)==1:
                    for i,w in enumerate(words):
                        require(mem(block+8*i)==w,'callee sum')
                else:
                    require(reg(r.rax)==length,'callee length')
                continue
            require(npc==ret,'return address')
            require(reg(r.rsp)==sp+b(8),'exit stack')
            for name,v in zip(SAVED,saved):
                require(reg(getattr(r,name))==v,'saved '+name)
            if role=='entry':
                assert stores==list(range(len(stores))), 'displaced store sequence'
                require(reg(r.rax)==status,'status')
                require(a.ite(a.bvule(status,b(4)),status,b(0))==b(len(stores)),'store count')
                if seq:
                    assert seq==['add','norm']
                    require(a.lnot(invalid),'call domain')
                else:
                    require(invalid,'missing calls')
                for i in range(4):
                    require(mem(D+72+8*i)==a.ite(writes(i),words[i],old[i+9]),'output')
            else:
                if not rust:
                    require(reg(r.rdi)==base,'frame pointer')
                    require(reg(r.rsi)==scratch,'scratch pointer')
                if role=='add':
                    for i,w in enumerate(words):
                        require(mem(U+8*i)==w,'sum')
                else:
                    require(reg(r.rax)==length,'length')
            break
        if op=='call':
            assert role=='entry' and not returns and len(seq)<2
            callee=['add','norm'][len(seq)]
            seq.append(callee)
            require(oldsp==scratch,'aligned caller')
            require(reg(r.rdi)==(scratch if rust else base),'callee rdi')
            if not rust or callee=='add':
                require(reg(r.rsi)==(base if rust else scratch),'callee rsi')
            returns.append(fall)
            pc=roles[callee]
        elif op.startswith('j'):
            (operand,)=decoded.operands
            assert operand.type==cs.x86.X86_OP_IMM
            pc=operand.imm
            if op!='jmp':
                if len(conditions)==len(branch):
                    return None
                if not branch[len(conditions)]:
                    pc=fall
                # Check successor completeness independently of all subsequent
                # paths. Use complementary guards even if a decoder is wrong.
                require(a.lor([npc==b(fall),npc==b(operand.imm)]),'successor set')
                conditions.append(npc==b(fall) if pc==fall else npc!=b(fall))
                continue
        else:
            pc=fall
        require(npc==b(pc),'next pc')
    else:
        raise AssertionError('step bound')
    if not obligations:
        raise AssertionError('no symbolic obligations')
    bad=a.lor([a.lnot(x) for x,_ in obligations])
    query=a.land(conditions+[bad]) if conditions else bad
    if role=='entry':
        padded=[a.lor([invalid,a.bvugt(old[j],b(i)),old[3+3*j+i]==b(0)])
                for j in range(2) for i in range(3)]
        query=a.land(padded+[query])
    model,status_,ms=c.getModel(query,True)
    if status_!=SOLVER_STATE.UNSAT:
        raise AssertionError((role,branch,status_,str(model)[:500]))
    return len(visited),len(obligations),ms,visited

def verify(name):
    start=time.monotonic()
    blob=Path(name).read_bytes()
    code,roles=decode(blob)
    result={'sha256':hashlib.sha256(blob).hexdigest(),'roles':roles,'paths':{}}
    for role in roles:
        todo=['']
        record={}
        while todo:
            prefix=todo.pop()
            res=path(code,roles,'rust' in name,role,[int(x) for x in prefix])
            if res is None:
                todo.extend([prefix+'0',prefix+'1'])
                assert len(todo)<30
            else:
                record[prefix]=res
        result['paths'][role]=record
        print(name,role,len(record),file=sys.stderr)
    result['wall']=time.monotonic()-start
    return result

if __name__=='__main__':
    print(json.dumps({f:verify(f) for f in sys.argv[1:]},indent=1))
