"""AArch64 specialisation of the Experiment 35 bounded library path checker."""
import capstone as cs
from triton import TritonContext, Instruction, MemoryAccess, ARCH, MODE, SOLVER_STATE

if not __debug__:
    raise RuntimeError("assertions required")

OPS = set("ldp ldr str stp add adds adc sub subs sbc sbcs cmp mov cinc csel cset "
          "mul umulh madd b bl ret cbz tbz b.ne b.hi b.ls b.lo nop".split())


def decode(start, body):
    dis = cs.Cs(cs.CS_ARCH_ARM64, cs.CS_MODE_LITTLE_ENDIAN)
    dis.detail = True
    code = {i.address: i for i in dis.disasm(body, start)}
    assert start % 4 == 0 and len(code)*4 == len(body)
    for i in code.values():
        assert i.size == 4 and i.mnemonic in OPS, str(i)
        for operand in i.operands:
            if operand.type == cs.arm64.ARM64_OP_REG:
                # Scalar GP forms only. No SVE, SIMD, FP or system state.
                assert i.reg_name(operand.reg).startswith(("x", "w", "sp", "fp", "lr"))
    return code


def path(name, start, code, bits, poly, alias, limit):
    c = TritonContext(ARCH.AARCH64)
    c.setMode(MODE.AST_OPTIMIZATIONS, True)
    c.setMode(MODE.CONSTANT_FOLDING, True)
    c.setSolverTimeout(limit)
    a, r = c.getAstContext(), c.registers
    reg = c.getRegisterAst
    D, S = 0x100000, 0x200000
    O = D if alias else 0x300000

    def b(n):
        return a.bv(n, 64)

    def assign(dst, expr):
        c.assignSymbolicExpressionToRegister(c.newSymbolicExpression(expr), dst)

    def pair(l, h):
        return a.concat([h, l])

    def low(u):
        return a.extract(63, 0, u)

    def high(u):
        return a.extract(127, 64, u)

    def var(addr, key):
        m = MemoryAccess(addr, 8)
        c.symbolizeMemory(m, key)
        return c.getMemoryAst(m)

    def length(u):
        return a.ite(high(u) != b(0), b(2), a.ite(low(u) != b(0), b(1), b(0)))

    def plus(u, v):
        bot = low(u) + low(v)
        return pair(bot, high(u) + high(v) + a.ite(a.bvult(bot, low(u)), b(1), b(0)))

    # Each entry stands for one 64x64 product. Replacing the result by
    # fresh words weakens its constraints. Never identify distinct products.
    terms = []

    def term(u, v, wide=False):
        k = len(terms)
        bot = var(0x500000 + k*16, f'bot{k}')
        top = var(0x500008 + k*16, f'top{k}') if wide else None
        terms.append((u, v, bot, top))
        return bot, top

    def product(u, v):
        bot, top = term(low(u), low(v), True)
        left, _ = term(low(u), high(v))
        right, _ = term(high(u), low(v))
        return pair(bot, top + left + right)

    gprs = [f'x{i}' for i in range(31)]
    for key in gprs + ['sp', 'n', 'z', 'c', 'v']:
        v = getattr(r, key)
        c.setConcreteRegisterValue(v, dict(x0=D, x1=O, sp=S).get(key, 0))
        c.symbolizeRegister(v, key)
    base, sp, cap = reg(r.x0), reg(r.sp), reg(r.x2)
    if alias:
        assert name == 'add_into'
        assign(r.x1, base)
    dest = reg(r.x1)
    saved = {key: reg(getattr(r, key)) for key in gprs[18:]}
    data = [var(D+8*i, f'v{i}') for i in range(8)]
    x, y, z, w = [pair(*data[i:i+2]) for i in range(0, 8, 2)]
    payload = pair(var(0x600000, 'reslo'), var(0x600008, 'reshi')) if name == 'client' else x+y
    count = length(payload)
    status = a.ite(a.bvugt(cap, b(2)), b(255), a.ite(a.bvugt(count, cap), b(254), count))
    adapter = name in ('client', 'add_into')
    expected = {
        'client': lambda: status, 'add_into': lambda: status,
        'vlen': lambda: length(x),
        'vcmp': lambda: a.ite(a.bvult(x, y), b(0), a.ite(x == y, b(1), b(2))),
        'vadd': lambda: x+y, 'vsub': lambda: x-y, 'vmul': lambda: product(x, y),
        'vmadd': lambda: plus(product(x, y), z),
        'poly': lambda: plus(product(plus(product(y, x), z), x), w),
    }[name]()
    size = {'client': 0, 'vlen': 16, 'poly': 64, 'vmadd': 48}.get(name, 32)
    pc = start
    calls = 0
    stack, wrote = set(), set()
    conditions, checks = [], []
    queries = []

    def unsat(test, label, allow_sat=False):
        if not test.isSymbolized():
            return not test.evaluate()
        model, result, ms = c.getModel(test, True)
        queries.append((label, ms, result))
        if result == SOLVER_STATE.UNSAT:
            return True
        if result == SOLVER_STATE.SAT and allow_sat:
            return False
        raise ValueError((label, bits, result, ms, str(model)[:250]))

    for step in range(128):
        decoded = code[pc]
        op = decoded.mnemonic
        ins = Instruction(pc, bytes(decoded.bytes))
        if op in ('mul', 'umulh', 'madd'):
            assert not conditions and terms
            regs = [getattr(r, decoded.reg_name(o.reg)) for o in decoded.operands]
            dst, src1, src2 = regs[:3]
            u, v = reg(src1), reg(src2)
            for left, right, bot, top in terms:
                if op == 'umulh' and top is None:
                    continue
                same = a.lor([a.land([u == left, v == right]), a.land([v == left, u == right])])
                if unsat(a.lnot(same), 'operands', allow_sat=True):
                    break
            else:
                raise ValueError('unmatched product ' + str(decoded))
            actual = high(a.zx(64, u) * a.zx(64, v)) if op == 'umulh' else u*v
            replacement = top if op == 'umulh' else bot
            if op == 'madd':
                actual = actual + reg(regs[3])
                replacement = replacement + reg(regs[3])
        assert c.processing(ins) == 0 and ins.getSize() == 4, str(decoded)
        if op in ('mul', 'umulh', 'madd'):
            assert unsat(reg(dst) != actual, 'instruction')
            assign(dst, replacement)
        # Only the GCC adapter uses the stack. Its two pair spills occupy
        # exactly 32 bytes. The workers use no stack or red zone.
        depth = S - c.getConcreteRegisterValue(r.sp)
        assert depth == 0 or (depth == 32 and name == 'client')
        checks.append(reg(r.sp) == sp - b(depth))
        for write, accesses in [(False, ins.getLoadAccess()), (True, ins.getStoreAccess())]:
            assert len(accesses) == int(op in (('str', 'stp') if write else ('ldr', 'ldp')))
            for m, _ in accesses:
                addr, n, ea = m.getAddress(), m.getSize(), m.getLeaAst()
                assert addr % 8 == 0 and n == (16 if op in ('stp', 'ldp') else 8)
                words = set(range(addr, addr+n, 8))
                if adapter and write and O <= addr and addr+n <= O+16:
                    checks.append(ea == dest + b(addr-O))
                    assert not words & wrote
                    wrote.update(words)
                elif not write and D <= addr and addr+n <= D+size:
                    checks.append(ea == base + b(addr-D))
                else:
                    assert name == 'client' and S-32 <= addr and addr+n <= S, ('bounds', str(decoded))
                    checks.append(ea == sp - b(S-addr))
                    if write:
                        assert depth == 32
                        stack.update(words)
                    else:
                        assert words <= stack
        npc = reg(r.pc)
        fall = pc+4
        if op == 'ret':
            checks.extend([npc == saved['x30'], reg(r.sp) == sp])
            checks.extend(reg(getattr(r, key)) == v for key, v in saved.items())
            if adapter:
                if name == 'client':
                    checks.append(a.bvule(cap, b(2)) if calls else a.bvugt(cap, b(2)))
                for j, val in enumerate([low(payload), high(payload)]):
                    live = a.lor([status == b(1), status == b(2)]) if j == 0 else status == b(2)
                    ptr = O + j*8
                    if ptr in wrote:
                        checks.extend([live, c.getMemoryAst(MemoryAccess(ptr, 8)) == val])
                    else:
                        checks.append(a.lnot(live))
            result = reg(r.x0) if expected.getBitvectorSize() == 64 else pair(reg(r.x0), reg(r.x1))
            checks.append(result == expected)
            break
        if op == 'bl':
            assert name == 'client' and calls == 0 and depth == 32
            assert decoded.operands[0].imm == poly, 'call target'
            checks.extend([npc == b(poly), reg(r.x30) == b(fall), reg(r.x0) == base])
            calls += 1
            # Apply the separately discharged poly summary at this address.
            # Its leaf proof fixes X30 and SP, and excludes stores.
            for key in gprs[2:18] + ['n', 'z', 'c', 'v']:
                c.symbolizeRegister(getattr(r, key), 'clobber_' + key)
            assign(r.x0, low(payload))
            assign(r.x1, high(payload))
            pc = fall
            continue
        if op == 'b' or op.startswith('b.') or op in ('cbz', 'tbz'):
            assert decoded.operands[-1].type == cs.arm64.ARM64_OP_IMM
            target = decoded.operands[-1].imm
            if op != 'b':
                if len(conditions) == len(bits):
                    return None
                taken = bits[len(conditions)] == '1'
                checks.append(a.lor([npc == b(target), npc == b(fall)]))
                conditions.append(npc != b(fall) if taken else npc == b(fall))
                pc = target if taken else fall
                continue
            fall = target
        checks.append(npc == b(fall))
        pc = fall
    else:
        raise ValueError('step limit')
    bad = a.lnot(a.land(checks))
    query = a.land(conditions + [bad]) if conditions else bad
    assert unsat(query, 'exit')
    return dict(steps=step+1, obligations=len(checks), queries=queries)


def verify(symbols, name, alias=False, limit=1500):
    start, body = symbols[name]
    code = decode(start, body)
    todo = ['']
    checked = {}
    while todo:
        bits = todo.pop()
        assert len(bits) < 16
        result = path(name, start, code, bits, symbols['poly'][0], alias, limit)
        if result is None:
            todo.extend((bits+'0', bits+'1'))
        else:
            checked[bits] = result
    return checked
