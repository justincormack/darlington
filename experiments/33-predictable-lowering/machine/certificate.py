"""Narrow BHbaseR3 translation check. Trust named templates and x86 semantics below."""
from pathlib import Path
import copy, gzip, hashlib, json, re, shutil, sys, time
import capstone as cs
import elftools
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build

W = build.W / "machine/cert"
W.mkdir(exist_ok=True, parents=True)
SRC = HERE.parent / "src/BHbase.rs"
REAL = build.BUILD / "BHbaseR3"
POST = "post.bc"
LINKS = ["0.so", "32.so"]
TABLE = bytes(i.bit_count() for i in range(16))
LITERAL = "<32 x i8> <" + ", ".join("i8 " + str(i) for i in TABLE * 2) + ">"
STAGES = dict(selected="after=finalize-isel", virtual="before=greedy", allocated="after=virtregrewriter")

def sha(x):
    return hashlib.sha256(x).hexdigest()

def rebuild():
    """Tie both stop points to the actual compiler run by an identical complete rebuild."""
    log = []
    shutil.copyfile(SRC, W / "kernel.rs")
    build.frontend(W, log, "H")
    build.normalize(W, log, "R")
    build.lower(W, log, "3")
    build.link(W, log)
    files = ["input.bc", POST, "leaf.o", *LINKS]
    for key in files:
        assert (W/key).read_bytes() == (REAL/key).read_bytes(), key
    text = dict(source=SRC.read_text(), flat=build.ir(W, log, POST)["text"])
    for key, point in STAGES.items():
        text[key] = build.run(W, log, key, build.llc + [
            "-O3", "-stop-" + point, POST, "-o", "-"])
    return log, text, files

def exact(s, items):
    for it in items:
        assert s.count(it) == 1, it

def source(c, src):
    w, mask, low, table = c["source"]
    s = "".join(src.split())
    digits = "".join(str(i)+"," for i in TABLE)
    exact(s, [f"let{table}=_mm256_broadcastsi128_si256(_mm_setr_epi8({digits}));"
              f"let{mask}=_mm256_set1_epi8(15);",
              "letmuti=first;letmutsums=zero;whileend.wrapping_sub(i)>=4{"
              f"let{w}=_mm256_loadu_si256(x.add(i).cast());"
              f"let{low}=_mm256_and_si256({w},{mask});"
              f"lethigh=_mm256_and_si256(_mm256_srli_epi16::<4>({w}),{mask});"
              f"letcounts=_mm256_add_epi8(_mm256_shuffle_epi8({table},{low}),",
              "i=i.wrapping_add(4);}"])

def flat(c, ir):
    w, b, lo, out = c["flat"]
    exact(ir, [
        "%i.sroa.0.0 = phi i64 [ %first, %bb6 ], [ %_41, %bb8 ]",
        "%_27 = sub i64 %end, %i.sroa.0.0\n  %_26 = icmp ugt i64 %_27, 3\n  br i1 %_26, label %bb8, label %bb18",
        "%_31 = getelementptr inbounds nuw [8 x i8], ptr %x, i64 %i.sroa.0.0",
        f"{w} = load <4 x i64>, ptr %_31, align 1,",
        f"{b} = bitcast <4 x i64> {w} to <32 x i8>",
        f"{lo} = and <32 x i8> {b}, splat (i8 15)",
        f"{out} = call <32 x i8> @llvm.x86.avx2.pshuf.b({LITERAL}, <32 x i8> {lo})",
        "%_41 = add i64 %i.sroa.0.0, 4\n  br label %bb7"])

def mir(c, phase, text):
    base, i, w, high, mask, low, tab, out = c[phase]
    assert re.findall(r"- id: +(\d+)\n +value: +'(.+)'", text) == [
        ("0", "<32 x i8> splat (i8 15)"), ("1", LITERAL)]
    body = text.split("body:", 1)[1]
    body = re.sub(r"(:vr256|:gr64_nosp|:gr64|killed |renamable )", "", body)
    body = "\n".join(v.strip().split(" ::")[0] for v in body.splitlines())
    block = body.split("bb.6.bb8:", 1)[1].split("bb.7.bb25:", 1)[0]
    constants = [
        f"{r} = VMOVAPSYrm $rip, 1, $noreg, %const.{j}, $noreg"
        for j, r in enumerate((mask, tab))]
    seq = [f"{w} = VMOVUPSYrm {base}, 8, {i}, 0, $noreg", f"{high} = VPSRLWYri {w}, 4",
           f"{low} = VPANDYrr {w}, {mask}", f"{out} = VPSHUFBYrr {tab}, {low}"]
    if phase == "selected":
        exact(body, [f"{i} = PHI %3, %bb.3, %11, %bb.6"])
        seq.insert(2, constants[0])
        seq.insert(4, constants[1])
    else:
        exact(body.split("bb.1.bb5:", 1)[0], constants)
        exact(body, [f"{i} = COPY " + ("%3" if phase == "virtual" else "$r11")])
    if phase != "allocated":
        exact(body, [f"{base} = COPY $rdi"])
    dst = "%11" if phase == "selected" else i
    exact(block, ["\n".join(seq), f"{dst} = ADD64ri32 {i}, 4, implicit-def dead $eflags"])
    return seq

def image(name):
    with (REAL / name).open("rb") as f:
        e = ELFFile(f)
        assert e["e_type"] == "ET_DYN" and e["e_machine"] == "EM_X86_64"
        start = e.get_section_by_name(".symtab").get_symbol_by_name("work")[0]
        entry, size = start["st_value"], start["st_size"]
        assert entry == 8192 + int(name.split(".")[0])
        assert not any(s["sh_type"] in ("SHT_REL", "SHT_RELA") for s in e.iter_sections())
        segs = [(s["p_vaddr"], s["p_flags"], s.data()) for s in e.iter_segments() if s["p_type"] == "PT_LOAD"]
        return entry, size, segs

def read(img, pc, n, flags):
    (b,) = [blob[pc-a:pc-a+n] for a, fl, blob in img[2] if fl == flags and a <= pc <= a+len(blob)-n]
    return b

def linked(c, img):
    entry, size, _ = img
    dis = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64)
    dis.detail = True
    ops = list(dis.disasm(read(img, entry, size, 5), entry))
    assert sum(op.size for op in ops) == size
    p = {op.address-entry: op for op in ops}
    # Relative offsets are part of the proposal. Require the exact decoded slice and loop.
    assert c["offsets"] == [7, 16, 96, 102, 107, 111]
    assert [i for i in p if i < 31] == [0,2,4,5,7,16,25,29]
    assert [i for i in p if 86 <= i <= 151] == [86,89,93,95,96,102,107,111,116,120,125,129,133,137,141,145,149,151]
    def ins(i):
        return p[i].mnemonic + " " + p[i].op_str
    assert [ins(i) for i in (0,2,4,5,25,29)] == [
        "push r15", "push r14", "push rbx", "xor eax, eax",
        "vpxor xmm2, xmm2, xmm2", f"jmp {entry+45:#x}"]
    # Check live table and mask. VEX xmm writes also clobber their ymm aliases.
    for off, op in p.items():
        if off < 25 or off >= 270:
            continue
        assert not op.mnemonic.startswith(("call", "vzero"))
        for rid in op.regs_access()[1]:
            assert op.reg_name(rid) not in {"xmm0","xmm1","ymm0","ymm1","zmm0","zmm1","rdi","edi","di","dil"}
    constants = {}
    for off, mnem, reg, n in [(7, "vpbroadcastd", "ymm0", 4), (16, "vbroadcasti128", "ymm1", 16)]:
        op = p[off]
        dst, mem = op.operands
        assert op.mnemonic == mnem and op.reg_name(dst.reg) == reg
        assert mem.type == cs.x86.X86_OP_MEM and mem.size == n
        assert op.reg_name(mem.mem.base) == "rip" and not mem.mem.index and not mem.mem.segment
        addr = op.address + op.size + mem.mem.disp
        constants[reg] = (addr, read(img, addr, n, 4) * (32//n))
    mask, tab = constants["ymm0"][1], constants["ymm1"][1]
    assert mask == bytes([15])*32 and tab == TABLE*2
    # Bind the initial cursor and length for a query with rax=j, rdx=q, rcx=m.
    assert [ins(i) for i in p if 45 <= i < 86] == [
        "cmp rax, rcx", f"jae {entry+270:#x}", "mov r10d, dword ptr [rdx + rax*8]",
        "mov esi, dword ptr [rdx + rax*8 + 4]", "mov r11d, r10d", "shr r11d, 6",
        "mov r9d, esi", "shr r9d, 6", "mov rbx, r9", "sub rbx, r11",
        "vpxor xmm3, xmm3, xmm3"]
    assert [ins(i) for i in (86,89,93,95)] == [
        "mov r14, r11", "cmp rbx, 3", f"jbe {entry+151:#x}", "nop "]
    assert ins(96) == "vmovdqu ymm4, ymmword ptr [rdi + r14*8]"
    assert ins(102) == "vpsrlw ymm5, ymm4, 4"
    assert ins(107) in {"vpand ymm4, ymm4, ymm0", "vpand ymm4, ymm0, ymm4"}
    assert ins(111) == "vpshufb ymm4, ymm1, ymm4"
    assert [ins(i) for i in (116,120,125,129,133,137,141,145,149)] == [
        "vpand ymm5, ymm5, ymm0", "vpshufb ymm5, ymm1, ymm5", "vpaddb ymm4, ymm4, ymm5",
        "vpsadbw ymm4, ymm4, ymm2", "vpaddq ymm3, ymm3, ymm4", "add r14, 4",
        "add rbx, -4", "cmp rbx, 3", f"ja {entry+96:#x}"]
    # Each independent lookup reads only that same byte of input and one constant byte.
    # A 128-bit half is selected by the destination byte, even in the high half.
    assert len(c["lanes"]) == 32
    for lane, src in enumerate(c["lanes"]):
        assert src == lane
        for b in range(256):
            ctrl = b & mask[src]
            actual = 0 if ctrl & 128 else tab[(lane & 16) + (ctrl & 15)]
            assert actual == (b & 15).bit_count()
    return dict(entry=entry, constants={r:[a,v.hex()] for r,(a,v) in constants.items()},
                steps=[[i,p[i].bytes.hex(),ins(i)] for i in p if i < 151])

def check(c, t, imgs):
    assert c["assumptions"] == (
        "x[0..n) is an immutable readable disjoint array of aligned u64, "
        "0 <= first <= i <= end <= n <= 8192. Valid System V caller. "
        "Immutable ELF image and local constants at both placements. AVX2 on little-endian x86-64.")
    assert c["mask"] == 15 and c["width"] == 32 and c["limit"] == 8192 and c["stride"] == 4
    source(c,t["source"])
    flat(c,t["flat"])
    records = {k:mir(c,k,t[k]) for k in STAGES}
    assert c["allocated"] == ["$rdi","$r14","$ymm4","$ymm5","$ymm0","$ymm4","$ymm1","$ymm4"]
    # Conditional remaining-length induction. All possible remaining lengths of a query.
    for rem in range(c["limit"]+1):
        assert (rem > 3) == (rem >= c["stride"])
        if rem > 3:
            assert c["width"] <= 8*rem and 0 <= rem-c["stride"] < rem
            assert (rem-4 > 3) == (rem >= 8)
    records["linked"] = [linked(c,img) for img in imgs]
    return records

def faults(c, t, imgs):
    """Re-execute rather than rejecting all changed inputs at the receipt boundary."""
    outcomes = {}
    def try_case(name, expected, fn):
        try:
            fn()
            ok = True
        except AssertionError:
            ok = False
        assert ok == expected, name
        outcomes[name] = "accepted" if ok else "rejected"
    for name, key, v in [
        ("withdrawn caller", "assumptions", "withdrawn"),
        ("wrong bound", "limit", 8193), ("wrong step", "stride", 8),
        ("wrong lane", "lanes", c["lanes"][::-1]),
        ("missing step", "offsets", c["offsets"][:-1]),
        ("stale cursor", "virtual", c["selected"])]:
        try_case(name, False, lambda:check({**c, key:v}, t, imgs))
    for name, key, a,b in [
        ("source mask", "source", "set1_epi8(15)", "set1_epi8(7)"),
        ("flat operand", "flat", "<32 x i8> %6)", "<32 x i8> %8)"),
        ("selected scale", "selected", "VMOVUPSYrm %25, 8,", "VMOVUPSYrm %25, 4,"),
        ("virtual lookup", "virtual", "VPSHUFBYrr %71, %70", "VPSHUFBYrr %71, %73"),
        ("allocation", "allocated", "VPANDYrr killed renamable $ymm4", "VPANDYrr killed renamable $ymm5")]:
        assert a in t[key]
        try_case(name, False, lambda:check(c, {**t,key:t[key].replace(a,b)}, imgs))
    renamed = copy.deepcopy(c)
    renamed["virtual"][5] = "%700"
    try_case("consistent local renaming", True, lambda:check(
        renamed, {**t, "virtual":re.sub(r"%70\b","%700",t["virtual"])}, imgs))
    for name, pc, old, new, ok in [
        ("swapped mask operands",0x206b,"c5dddbe0","c5fddbe4",True),
        ("bad lookup operand",0x206f,"c4e27500e4","c4e27500e5",False),
        ("wrong stride",0x2089,"4983c604","4983c608",False),
        ("wrong exit threshold",0x2091,"4883fb03","4883fb02",False),
        ("damaged constant",0x305f,"04","05",False)]:
        entry, size, segs = imgs[0]
        segments = []
        for a, flags, data in segs:
            if a <= pc < a+len(data):
                i = pc-a
                before = bytes.fromhex(old)
                assert data[i:i+len(before)] == before
                data = data[:i]+bytes.fromhex(new)+data[i+len(before):]
            segments.append((a,flags,data))
        assert segments != segs
        try_case(name, ok, lambda:linked(c, (entry,size,segments)))
    return outcomes

def digest(obj):
    return sha(json.dumps(obj,sort_keys=True).encode())

def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    start = time.monotonic()
    log, t, files = rebuild()
    timings = dict(build=time.monotonic()-start)
    begin = time.monotonic()
    c = json.loads((HERE / "claim.json").read_text())
    imgs = [image(k) for k in LINKS]
    bind = dict(proposal=digest(c), stage={k:sha(v.encode()) for k,v in t.items()},
                binaries={k:build.hashfile(W/k) for k in files},
                checker=build.hashfile(Path(__file__)), contract=build.hashfile(HERE.parent / "registration.md"),
                bitmap=sha((build.common + build.spec["B"]).encode()),
                capstone=cs.__version__, elftools=elftools.__version__,
                tools={k:build.hashfile(build.L/k) for k in ("opt","llc","llvm-dis")},
                rust=build.run(W,log,"compiler",["rustc","-vV"]),
                linker=build.run(W,log,"linker",["ld","--version"]))
    timings["bind"] = time.monotonic()-begin
    begin = time.monotonic()
    record = check(c,t,imgs)
    timings["check"] = time.monotonic()-begin
    begin = time.monotonic()
    controls = faults(c,t,imgs)
    identity = digest([bind,record])
    assert digest([{**bind,"proposal":digest({**c,"assumptions":"withdrawn"})},record]) != identity
    controls["withdrawn caller (cache only)"] = "invalidated"
    timings["controls"] = time.monotonic()-begin
    receipt = dict(identity=identity, bind=bind, record=record, controls=controls,
                   timings=timings, log=log, snapshots=t)
    data = gzip.compress(json.dumps(receipt).encode(), mtime=0)
    (W/"certificate.json.gz").write_bytes(data)
    saved = HERE / "certificate.json.gz"
    if saved.exists():
        old = json.loads(gzip.decompress(saved.read_bytes()))
        assert old["identity"] == digest([old["bind"],old["record"]]) == identity
        assert controls == old["controls"]
    print(identity, controls, timings)

if __name__ == "__main__":
    main()
