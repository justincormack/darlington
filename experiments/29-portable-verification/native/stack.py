"""Check direct stack usage from linked System V x86-64 worker code."""

from pathlib import Path
from hashlib import sha256
import capstone as cs
from capstone.x86 import X86_OP_REG, X86_OP_MEM, X86_OP_IMM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


class Unknown(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Unknown(why)


def disassemble(raw, entry):
    decoder = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64)
    decoder.detail = True
    return {i.address: i for i in decoder.disasm(raw, entry)}


def extract(path):
    """Read executable load segments. Resolve only fixed read-only local fill slots."""
    with path.open("rb") as f:
        elf = ELFFile(f)
        need(elf["e_type"] == "ET_EXEC" and elf["e_machine"] == "EM_X86_64", "ELF")

        def load(pc, size):
            return next(
                (s, s.data()[pc - s["p_vaddr"] : pc - s["p_vaddr"] + size])
                for s in elf.iter_segments()
                if s["p_type"] == "PT_LOAD"
                and s["p_vaddr"] <= pc
                and pc + size <= s["p_vaddr"] + s["p_filesz"]
            )

        syms = {
            s.name: (s["st_value"], s["st_size"])
            for s in elf.get_section_by_name(".symtab").iter_symbols()
            if s.name in ("work", "__wrap_memset")
        }
        code = {}
        for pc, size in syms.values():
            s, raw = load(pc, size)
            need(s["p_flags"] == 5, "worker segment")
            code.update(disassemble(raw, pc))
        fixed = {}
        if "__wrap_memset" in syms:
            reloc = [
                r["r_offset"]
                for s in elf.iter_sections()
                if isinstance(s, RelocationSection)
                for r in s.iter_relocations()
            ]
            for s in elf.iter_segments():
                if s["p_type"] == "PT_GNU_RELRO":
                    for q in range(0, s["p_filesz"] - 7, 8):
                        if (
                            int.from_bytes(s.data()[q : q + 8], "little")
                            == syms["__wrap_memset"][0]
                        ):
                            a = s["p_vaddr"] + q
                            if (
                                all(abs(r - a) >= 8 for r in reloc)
                                and int.from_bytes(load(a, 8)[1], "little")
                                == syms["__wrap_memset"][0]
                            ):
                                fixed[a] = syms["__wrap_memset"][0]
        return syms["work"][0], code, fixed


ORDINARY = set(
    """add and bzhi cmp dec inc lea mov movabs nop or popcnt shl shlx shr shrx sub test
    vbroadcasti128 vbroadcastss vextracti128 vmovaps vmovd vmovdqa vmovdqu vmovq vmovups
    vpaddb vpaddd vpaddq vpand vpbroadcastd vpbroadcastq vpermd vpextrq vpor vpsadbw vpshufb
    vpshufd vpsllq vpsrlw vptest vpxor vxorps vzeroupper xchg xor""".split()
) | {"rep stosb"}
CONTROL = set("ja jae jb jbe je jmp jne call".split())
SP = {"rsp", "esp", "spl", "sp"}
BP = {"rbp", "ebp", "bpl", "bp"}


def target(i, fixed):
    (operand,) = i.operands
    if operand.type == X86_OP_IMM:
        return operand.imm
    if (
        operand.type == X86_OP_MEM
        and i.reg_name(operand.mem.base) == "rip"
        and not operand.mem.index
        and not operand.mem.segment
        and i.addr_size == 8
    ):
        slot = i.address + i.size + operand.mem.disp
        if slot in fixed:
            return fixed[slot]
    raise Unknown("indirect control")


def trace(entry, code, fixed, residue):
    # depth counts bytes below the pre-call RSP. Keep exact return context.
    # index fact lasts only one instruction after a checked branch.
    todo = [(entry, (), 8, None, False, None)]
    seen = {}
    peak = 0
    aliases = set()
    exits = 0
    linear = True
    red = 0
    try:
        while todo:
            pc, calls, depth, frame, bounded, compared = todo.pop()
            key = (pc, calls)
            state = depth, frame, bounded, compared
            if key in seen:
                need(state == seen[key], "inconsistent join")
                continue
            seen[key] = state
            need(len(seen) <= 20000 and len(calls) < 16, "analysis bound")
            need(pc in code, "edge outside work or fill")
            i = code[pc]
            op, a = i.mnemonic, i.op_str
            args = i.operands
            succ = pc + i.size
            floor = calls[-1][1] + 8 if calls else 8
            need(depth >= floor, "underflow")
            peak = max(peak, depth)
            if linear and depth > 4096:
                return dict(status="excess", at_least=depth, pc=pc, n=len(seen))
            if op in {"push", "pop"}:
                need(
                    len(args) == 1
                    and args[0].type == X86_OP_REG
                    and args[0].size == 8
                    and a != "rsp",
                    "save",
                )
                if op == "pop" and a == "rbp":
                    frame = None
                depth += 8 if op == "push" else -8
            elif op == "ret":
                need(not a and depth == floor, "return depth")
                if calls:
                    dest, before, oldframe = calls[-1]
                    todo.append((dest, calls[:-1], before, oldframe, False, None))
                else:
                    exits += 1
                continue
            elif op in CONTROL:
                dest = target(i, fixed)
                linear = False
                if op == "call":
                    need(depth % 16 == 0, "call alignment")
                    todo.append(
                        (
                            dest,
                            calls + ((succ, depth, frame),),
                            depth + 8,
                            None,
                            False,
                            None,
                        )
                    )
                    continue
                todo.append(
                    (dest, calls, depth, frame, op == "jbe" and compared == "rbx", None)
                )
                if op == "jmp":
                    continue
                todo.append(
                    (succ, calls, depth, frame, op == "ja" and compared == "rbx", None)
                )
                continue
            elif (
                op in ("sub", "add", "and")
                and args[0].type == X86_OP_REG
                and i.reg_name(args[0].reg) == "rsp"
            ):
                need(args[1].type == X86_OP_IMM, "dynamic adjustment")
                value = args[1].imm
                if op == "and":
                    need(
                        value & ((1 << 64) - 1) == (1 << 64) - 32,
                        "unexpected alignment",
                    )
                    depth += (residue - depth) % 32
                else:
                    depth += value if op == "sub" else -value
            elif op == "mov" and a == "rbp, rsp":
                frame = depth
            elif op == "lea" and a == "rsp, [rbp - 0x28]":
                need(frame is not None, "lost frame base")
                depth = frame + 40
            elif op == "mov" and a == "r11, rsp":
                # Probe cursor copied by large-frame prologue. Only allowed
                # when a straight-line excess is proven before any branch.
                need(
                    linear
                    and i.address + 3 in code
                    and code[i.address + 3].mnemonic == "sub"
                    and code[i.address + 3].op_str.startswith("r11, 0x"),
                    "probe",
                )
                nxt = code[i.address + 3]
                n = code.get(nxt.address + nxt.size)
                need(
                    n and n.mnemonic == "sub" and n.op_str == "rsp, 0x1000",
                    "probe step",
                )
            else:
                need(op in ORDINARY, "opcode")
                reads, writes = i.regs_access()
                need(
                    not SP.intersection(i.reg_name(r) for r in writes),
                    "unknown RSP update",
                )
                if frame is not None:
                    need(
                        not BP.intersection(i.reg_name(r) for r in writes), "lost frame"
                    )
                for arg in args:
                    if arg.type == X86_OP_REG:
                        need(i.reg_name(arg.reg) not in SP, "RSP copy")
                    if arg.type != X86_OP_MEM or op == "nop":
                        continue
                    m = arg.mem
                    base = i.reg_name(m.base)
                    index = i.reg_name(m.index)
                    need(index not in SP, "stack index")
                    if base in SP or (frame is not None and base in BP):
                        need(
                            base == "rsp" and not m.segment and i.addr_size == 8,
                            "unsupported stack address",
                        )
                        if index:
                            need(
                                index == "rbx" and bounded and m.scale == 4,
                                "indexed stack",
                            )
                        low = depth - m.disp
                        if op == "lea":
                            need(
                                not index and floor < low <= depth,
                                "escaped stack address",
                            )
                            aliases.add(pc)
                        else:
                            need(
                                arg.size > 0
                                and low - arg.size - (12 if index else 0) >= floor,
                                "save boundary",
                            )
                            need(low - depth <= 128, "outside red zone")
                            peak = max(peak, low)
                            red = max(red, low - depth)
            todo.append(
                (
                    succ,
                    calls,
                    depth,
                    frame,
                    False,
                    "rbx" if op == "cmp" and a == "rbx, 3" else None,
                )
            )
        need(exits, "no return")
        return dict(
            status="bound", peak=peak, red=red, n=len(seen), aliases=sorted(aliases)
        )
    except Unknown as exc:
        return dict(status="unknown", pc=pc, reason=str(exc), n=len(seen))


def binding(path):
    return dict(
        binary=sha256(path.read_bytes()).hexdigest(),
        checker=sha256(Path(__file__).read_bytes()).hexdigest(),
        capstone=cs.__version__,
    )


def certificate(path):
    view = extract(path)
    return dict(
        binding=binding(path),
        residues=[trace(*view, r) for r in (0, 16)],
        fixed=view[-1],
    )


def assess(path, certificate, budget):
    if binding(path) != certificate["binding"]:
        return "stale"
    rows = certificate["residues"]
    if any(x.get("at_least", 0) > budget for x in rows):
        return "excess"
    if not all(x["status"] == "bound" for x in rows):
        return "unknown"
    return "fits" if max(x["peak"] for x in rows) <= budget else "over-bound"
