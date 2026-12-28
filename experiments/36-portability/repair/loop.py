"""Induction at user-supplied cuts in the reviewed scalar leaf subset."""
import io, sys, json, hashlib, time
from pathlib import Path
from elftools.elf.elffile import ELFFile
import capstone as cs
from triton import ARCH, MODE, TritonContext, Instruction, MemoryAccess, SOLVER_STATE

if not __debug__:
    raise RuntimeError('Assertions required')

def decode(blob):
    elf=ELFFile(io.BytesIO(blob))
    assert elf.header.e_type=='ET_EXEC' and elf.little_endian and elf.elfclass==64
    arm={'EM_AARCH64':True,'EM_X86_64':False}[elf.header.e_machine]
    (sym,)=elf.get_section_by_name('.symtab').get_symbol_by_name('step')
    start,size=sym['st_value'],sym['st_size']
    assert size and sym['st_info']['type']=='STT_FUNC'
    (seg,)=[s for s in elf.iter_segments() if s['p_type']=='PT_LOAD' and s['p_flags']&1 and
            s['p_vaddr']<=start and start+size<=s['p_vaddr']+s['p_filesz']]
    raw=seg.data()[start-seg['p_vaddr']:start-seg['p_vaddr']+size]
    dis=cs.Cs(cs.CS_ARCH_ARM64,0) if arm else cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_64)
    dis.detail=True
    code={i.address:i for i in dis.disasm(raw,start)}
    assert sum(i.size for i in code.values())==size
    return arm,start,raw,code

# Additional reviewed encodings only. Pushes/pops must be balanced and
# operate exclusively on the private LIFO save area below the return slot.
SAVE={'rbx':'53','rbp':'55','r14':'4156'}
RESTORE={'rbx':'5b','rbp':'5d','r14':'415e'}
def segment(arm,start,code,cuts,origin,bits):
    ctx=TritonContext(ARCH.AARCH64 if arm else ARCH.X86_64)
    for mode in (MODE.AST_OPTIMIZATIONS,MODE.CONSTANT_FOLDING):
        ctx.setMode(mode,True)
    ctx.setSolverTimeout(2000)
    f=ctx.getAstContext()
    bv=lambda k:f.bv(k,64)
    R=lambda name:getattr(ctx.registers,name)
    read=lambda name:ctx.getRegisterAst(R(name))
    def put(name,v):
        assert v.getBitvectorSize()==R(name).getBitSize()
        ctx.assignSymbolicExpressionToRegister(ctx.newSymbolicExpression(v),R(name))
    def var(addr,label,value=0):
        cell=MemoryAccess(addr,8)
        ctx.setConcreteMemoryValue(cell,value)
        ctx.symbolizeMemory(cell,label)
        return ctx.getMemoryAst(cell)
    if arm:
        args=['x'+str(k) for k in range(5)]
        saved=['x'+str(k) for k in range(19,31)]+['sp']
        regs=['x'+str(k) for k in range(31)]+['sp','n','z','c','v']
    else:
        args='rdi rsi rdx rcx r8'.split()
        saved='rbx rbp r12 r13 r14 r15 rsp'.split()
        regs='rax rbx rcx rdx rbp rsi rdi rsp r8 r9 r10 r11 r12 r13 r14 r15 cf zf af sf of pf'.split()
    stack=0x800008
    for name in regs:
        if name=='rsp': ctx.setConcreteRegisterValue(R(name),stack)
        ctx.symbolizeRegister(R(name),name)
    keep={name:read(name) for name in saved}
    target=read('x30') if arm else var(stack,'return')
    pointers=[0x100000,0x200000,0x300000]
    d,a,b,n,m,i,k=[var(0x900000+8*j,key,v) for j,(key,v) in enumerate(zip('dabnmik',pointers+[0]*4))]
    limbs=[[var(p+8*j,c+str(j)) for j in range(8)] for p,c in zip(pointers[1:],'AB')]
    cond=[f.bvule(m,n),f.bvule(n,bv(4097))]
    def saved_frame(spec):
        seq=spec.get('frame',[])
        assert isinstance(seq,list) and len(set(seq))==len(seq)
        assert not seq or (not arm and all(name in SAVE for name in seq))
        return seq.copy()
    frame=[] if origin is None else saved_frame(cuts[origin])
    def sp():
        return keep['rsp']-bv(8*len(frame))
    def slot(j):
        return MemoryAccess(stack-8*(j+1),8)
    def invariant(cut,idx,carry):
        spec=cuts[cut]
        eq=dict(zip(args,[d,a,b,n,m]))
        choices={'i':idx,'k':carry,'0':bv(0),'n':n,'m':m,'a':a,'b':b,'d':d,
                 'a+i':a+idx*bv(8),'b+i':b+idx*bv(8),'d+i':d+idx*bv(8),
                 'n-i':n-idx,'m-i':m-idx,'i8':idx*bv(8),'bit':f.extract(0,0,carry)}
        live=saved_frame(spec)
        if live:
            choices.update({'frame':keep['rsp']-bv(8*len(live)),'m-even':m&bv(2**64-2)})
        for key,role in spec['map'].items():
            assert key in regs and (key not in saved or key in live)
            if role=='_': eq.pop(key,None)
            else: eq[key]=choices[role]
        facts=[f.bvule(idx,n),f.bvule(carry,bv(1))]
        for test in spec.get('facts',[]):
            facts.append({'i<n':f.bvult(idx,n),'i<m':f.bvult(idx,m),'i<=m':f.bvule(idx,m),
                          'i>=m':f.bvuge(idx,m),'even':(idx&bv(1))==bv(0),
                          'i+1<n':f.bvult(idx+bv(1),n),'i+1<m':f.bvult(idx+bv(1),m),
                          'i=m':idx==m,'n-i even':((n-idx)&bv(1))==bv(0)}[test])
        return eq,facts
    if origin is None:
        i,k=bv(0),bv(0)
        for arg,v in zip(args,[d,a,b,n,m]): put(arg,v)
        pc=start
    else:
        # At an interior cut the saved values are arbitrary entry values.
        # The corresponding working registers are independent unless mapped.
        for j,name in enumerate(frame):
            ctx.assignSymbolicExpressionToMemory(ctx.newSymbolicExpression(keep[name]),slot(j))
            ctx.symbolizeRegister(R(name),'live_'+name)
        if frame: put('rsp',sp())
        eq,facts=invariant(origin,i,k)
        for name,v in eq.items(): put(name,v)
        cond+=facts
        pc=start+origin
    checks=[]
    steps=[]
    writes=0
    used=0
    def discharge():
        _,reach,reach_ms=ctx.getModel(f.land(cond),True)
        assert reach in (SOLVER_STATE.SAT,SOLVER_STATE.UNSAT),('feasibility',origin,bits,reach)
        false=[f.lnot(q) for q in checks if q.isSymbolized()]
        assert all(q.evaluate() for q in checks if not q.isSymbolized()),steps
        if false:
            bad=f.lor(false) if len(false)>1 else false[0]
            model,res,ms=ctx.getModel(f.land(cond+[bad]),True)
            if res!=SOLVER_STATE.UNSAT:
                raise ValueError((origin,bits,steps,res,ms,str(model)[:350]))
        else: ms=0
        return dict(origin=origin,branches=bits,steps=steps,words=writes,ms=ms,
                    feasible=reach==SOLVER_STATE.SAT,feasibility_ms=reach_ms)
    for _ in range(100):
        if pc-start in cuts and (steps or origin is None):
            dest=pc-start
            eq,facts=invariant(dest,i+bv(writes),k)
            checks.extend(facts)
            checks.extend(read(key)==value for key,value in eq.items())
            assert frame==saved_frame(cuts[dest]),('frame',steps,frame,dest)
            checks.extend(read(key)==value for key,value in keep.items() if key not in frame+['rsp'])
            if not arm: checks.append(read('rsp')==sp())
            checks.extend(ctx.getMemoryAst(slot(j))==keep[name] for j,name in enumerate(frame))
            if not writes and origin is not None:
                assert cuts[dest].get('rank',0)>cuts[origin].get('rank',0)
            return dict(discharge(),end=dest)
        inst=code[pc]
        op=inst.mnemonic
        steps.append(pc-start)
        if not arm:
            if any(inst.prefix) and op!='nop':
                raise ValueError("unsupported prefix "+str(inst))
            if op=='ret' and bytes(inst.bytes)!=b'\xc3':
                raise ValueError('ret form')
            if any(o.type==cs.CS_OP_MEM and o.mem.segment for o in inst.operands):
                raise ValueError('segment override')
        elif op=='ret' and bytes(inst.bytes)!=bytes.fromhex('c0035fd6'):
            raise ValueError('ret form')
        branch=op in ('cbnz','cbz','b','tbz','tbnz') or op.startswith('b.') if arm else op.startswith('j')
        if op in ('push','pop'):
            assert not arm
            codes=SAVE if op=='push' else RESTORE
            assert inst.op_str in codes and inst.bytes.hex()==codes[inst.op_str],str(inst)
        elif op in ('cinc','csinc','uxtb'):
            # CSINC Xd,Xn,Xn,LO (CINC HS), CSINC Wd,Wn,WZR,LO,
            # UBFM Wd,Wn,#0,#7. No SP, reserved register or flag updates.
            word=int.from_bytes(inst.bytes,'little')
            rd,rn,rm=word&31,(word>>5)&31,(word>>16)&31
            assert arm and rd<18 and rn<18
            if op=='cinc': assert word & ~0x1f03ff == 0x9a803400 and rm==rn
            elif op=='csinc': assert word & ~0x3ff == 0x1a9f3400
            else: assert word & ~0x3ff == 0x53001c00
        elif not branch and op not in ('mov','movz','movzx','movsx','and','ands','or','orr','eor','xor','test',
                'cmp','cmn','bt','ret','nop','inc','dec','add','adds','sub','subs','adc','adcs','sbb','sbc',
                'neg','cset','csel','ldr','str','ldur','stur','lea','shl','shr','lsl','lsr','tst','ubfx') and not op.startswith(('set','cmov')):
            raise ValueError(str(inst))
        if not arm: checks.append(read('rsp')==sp())
        tr=Instruction(pc,bytes(inst.bytes))
        assert ctx.processing(tr)==0 and tr.getSize()==inst.size,str(inst)
        loads,stores=tr.getLoadAccess(),tr.getStoreAccess()
        if op in ('push','pop'):
            name=inst.op_str
            if op=='push':
                assert name not in frame and not loads and len(stores)==1
                frame.append(name)
            else:
                assert frame and frame[-1]==name and not stores and len(loads)==1,('restore',steps,frame,name)
            (mem,value),=loads+stores
            assert mem.getSize()==8 and mem.getAddress()==slot(len(frame)-1).getAddress()
            checks.append(value==keep[name])
            if op=='pop':
                checks.append(read(name)==keep[name])
                frame.pop()
            loads,stores=[],[]
        if not arm:
            if op=='ret':
                assert not frame and len(loads)==1 and not stores
                checks.append(loads[0][1]==target)
            else: checks.append(read('rsp')==sp())
        for store,accesses in [(False,loads),(True,stores)]:
            for mem,value in accesses:
                assert mem.getSize()==8,str(inst)
                if op=='ret' and not arm:
                    assert not store and mem.getAddress()==stack
                    continue
                addr=mem.getAddress()
                region,offset=divmod(addr,0x100000)
                index=offset//8
                assert offset%8==0 and index<8 and region in (1,2,3),(addr,steps,str(inst))
                pos=i+bv(index)
                ea=mem.getLeaAst()
                assert ea is not None,str(inst)
                checks.extend([ea==[d,a,b][region-1]+pos*bv(8),f.bvult(pos,m if region==3 else n)])
                if not store:
                    assert region in (2,3) and index>=writes,(region,index,writes)
                else:
                    assert region==1 and index==writes
                    w=limbs[0][index]
                    t=f.ite(f.bvult(pos,m),limbs[1][index],bv(0))
                    total=f.zx(1,w)+f.zx(1,t)+f.zx(1,k)
                    checks.append(value==f.extract(63,0,total))
                    k=f.zx(63,f.extract(64,64,total))
                    writes+=1
        npc=read('pc' if arm else 'rip')
        fall=pc+inst.size
        if op=='ret':
            if not arm: keep['rsp']=keep['rsp']+bv(8)
            checks.extend([npc==target,i+bv(writes)==n,read('x0' if arm else 'rax')==k])
            checks.extend(read(key)==value for key,value in keep.items())
            return dict(discharge(),end='return')
        if branch:
            assert inst.operands[-1].type==cs.CS_OP_IMM
            to=inst.operands[-1].imm
            if op not in ('b','jmp'):
                if used==len(bits): return None
                checks.append(f.lor([npc==bv(to),npc==bv(fall)]))
                taken=bits[used]=='1'
                used+=1
                cond.append(npc!=bv(fall) if taken else npc==bv(fall))
                pc=to if taken else fall
                continue
            fall=to
        checks.append(npc==bv(fall))
        pc=fall
    raise ValueError('missing cut or cyclic path')

def verify(blob,config):
    arm,start,raw,code=decode(blob)
    cuts={int(s,0):c for s,c in config.items()}
    assert cuts and all(start+c in code for c in cuts)
    proofs=[]
    for origin in [None,*cuts]:
        todo=['']
        while todo:
            bits=todo.pop()
            assert len(bits)<10
            p=segment(arm,start,code,cuts,origin,bits)
            if p is None: todo.extend([bits+'0',bits+'1'])
            else: proofs.append(p)
    # Refuse inconsistent invariants, disconnected cuts and dead returns.
    assert {p['origin'] for p in proofs if p['feasible']}=={None,*cuts},'vacuous origin'
    reached={None}
    for _ in range(len(cuts)+1):
        reached.update({p['end'] for p in proofs if p['feasible'] and p['origin'] in reached})
    assert reached=={None,'return',*cuts},('unreachable',reached)
    return dict(sha256=hashlib.sha256(blob).hexdigest(),address=start,isa='arm' if arm else 'x86',
                bytes=raw.hex(),map=config,paths=proofs)

if __name__=='__main__':
    begin=time.monotonic()
    result=verify(Path(sys.argv[1]).read_bytes(),json.loads(Path(sys.argv[2]).read_text()))
    print(json.dumps(dict(result,seconds=time.monotonic()-begin)))
