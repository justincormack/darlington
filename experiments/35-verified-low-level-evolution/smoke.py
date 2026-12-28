from triton import ARCH, Instruction, TritonContext, SOLVER_STATE
c=TritonContext(ARCH.X86_64)
a=c.getAstContext()
r=c.registers
c.symbolizeRegister(r.rax,'x')
x=c.getRegisterAst(r.rax)
for op in ('4883c001','0f92c1'):
    inst=Instruction(bytes.fromhex(op))
    assert c.processing(inst)==0
    print(inst)
result=a.concat([c.getRegisterAst(r.cl),c.getRegisterAst(r.rax)])
for inc in (1,2):
    _,status,_=c.getModel(result != a.zx(8,x)+a.bv(inc,72),True)
    assert status==(SOLVER_STATE.UNSAT if inc==1 else SOLVER_STATE.SAT)
    print(inc,'unsat' if status==SOLVER_STATE.UNSAT else 'sat')
