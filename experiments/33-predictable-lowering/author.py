"""Commission isolated authors. Never required for replay."""
import concurrent.futures as cf
from pathlib import Path
import sys,os,subprocess,tempfile,random,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'23-property-discovery'))
import session as cli
W=ROOT.parents[1]/'.lake/e33'
cli.WORK=W
D=ROOT/'data'
SRC=ROOT/'src'
L=Path(subprocess.check_output(['rustc','--print','target-libdir'],text=True).strip()).parent/'bin'
ext=dict(H='rs',E='c',I='ll')
common="""Independent implementation study. Work ONLY inside current directory, standard system compilers/headers and Python stdlib. No network, delegation, outside projects or benchmarks. No inline assembly. AMD64 Linux SysV x86-64-v3. One exported work symbol, helpers internal, no external references, panic, heap or scratch. At most 4096 stack bytes including callees. Naturally aligned, valid nonwrapping disjoint buffers. Unaligned vector access. Only required output writes except allowed compaction suffix. Use readable explicit loops. No software unrolling, prefetch, or alternate algorithms. Input u64 words. All sizes usize. Can check compilation with sh check file. No other compiler options. Budget measured by time.monotonic()-float(open('origin').read()). Finish once saved."""
spec={
'B':"""void work(const u64*x,size_t n,const u32*q,size_t m,u32*out,u32*scratch). n,m=0..8192. For each query j, ordered u32 bit endpoints lo=q[2*j]<=hi=q[2*j+1]<=64*n, output u32 popcount of [lo,hi) LSB first. Do not touch scratch. No index, reuse, or read past n. Process words floor(lo/64) through floor(hi/64)-1. One vector of four words per iteration. Two VPSHUFB nibble lookups with repeated 16-byte popcount table per half, AND 15, high via 16-bit logical right shift by 4, byte addition, VPSADBW against zero, one vector of 4 wrapping qword sums, horizontal reduction. Remaining 0..3 words scalar popcount. Subtract low excluded popcount if lo%64 !=0 and add high prefix if hi%64 !=0. Handle same-word/empty correctly.""",
'C':"""C ABI struct {u64 count,sum;} work(const u64*x,size_t n,u64*out), 0<=n<=131072. Compact odd words stably and return count and modular u64 sum of retained words. Output n slots. Full-width stores beyond committed prefix allowed within n. Four u64 per iteration. Load unaligned vector, shift each word left 63, movemask_pd to get 4-bit mask. One constant 16x8 byte table indexed by mask, row holds pairs of dword selectors for retained words in order, widen 8 u8 to i32 for VPERMD on original 8 dwords. Store all four qwords at current output cursor. Advance by popcount(mask). Mask original odd qwords to zero others and add to a single vector of 4 wrapping qword sums, horizontal reduction. Scalar conditional-store tail for last 0..3. You may generate the literal table locally.""",
'T':"""u64 work(const u64*x,size_t n), 0<=n<=131072. Return sum of popcounts of all n-1 adjacent XORs (zero for n<2). Hold previous word, scalar loop exactly one new word per step, one wrapping u64 accumulator. REQUIRED internal noinline helper diff(u64 old,u64 new) returning u64 popcount(old XOR new), one call per adjacent pair including last. No other helper boundary in final machine code."""}
lang={
'H':"""Rust 2021 #![no_std], #[no_mangle] pub unsafe extern "C", repr(C) return pair if needed. Use ordinary core::arch x86_64 intrinsics for SIMD, named inline helper for repeated logic, raw pointers and wrapping arithmetic. Rustc 1.99.1 O3 panic abort.""",
'E':"""Clang 19 GNU C at -O3 with LLVM passes disabled. Use named macros for static expansion, vector_size(32) types and direct vector operations or __builtin_ia32_* builtins, __builtin_memcpy for alias-safe unaligned operations. No immintrin wrappers. E.g. char vector builtin __builtin_ia32_pshufb256, __builtin_ia32_psadbw256. For scalar also use named macro around calculation inside required noinline helper. No runtime policy parameter.""",
'I':"""Hand-author flat opaque-pointer LLVM IR for LLVM 23. No generated compiler IR or wrappers. Typed SSA phi loops. No alloca. Direct operations and intrinsics. Header target triple = "x86_64-unknown-linux-gnu". Use align 8 u64 buffers, align 4 u32. Avoid poison or invalid speculative loads. clang frontend prohibited. LLVM intrinsic names include llvm.x86.avx2.pshuf.b, llvm.x86.avx2.psad.bw, llvm.x86.avx2.permd, llvm.ctpop.i64. Verify with sh check file."""}
def command(rep):
    return {'H':'rustc --edition=2021 --crate-type=lib --crate-name=leaf -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cpanic=abort -Ccodegen-units=1 --emit=obj "$1" -o obj',
            'E':'clang-19 -march=x86-64-v3 -O3 -fPIC -Xclang -disable-llvm-passes -c "$1" -o obj',
            'I':f'{L}/opt -passes=verify "$1" -o tmp.bc && {L}/llc -O3 -mcpu=x86-64-v3 -relocation-model=pic -verify-machineinstrs -filetype=obj tmp.bc -o obj'}[rep]
def trial(pair):
    name,j=pair
    task,rep=name
    suffix=ext[rep]
    phase=sys.argv[1]
    dest=D/'authors'/f'{name}-{phase}.json.gz'
    assert not dest.exists()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'check').write_text(command(rep)+'\n')
        msg='\n'.join([common,lang[rep],spec[task]])
        if phase.startswith('base'):
            cap=180
            files=['base.'+suffix,'map.md']
            msg+=f"\n180s elapsed. Write base.{suffix} and concise map.md giving loop start phase, index and valid extent, accumulator decoding, live state and cleanup. Save early, check compilation and finish."
        else:
            (d/f'base.{suffix}').write_bytes((SRC/f'{name}base.{suffix}').read_bytes())
            cap=240 if phase=='edits' else 110
            modes=['helper','name','aggregate','order','param','constant','stress'] if phase=='edits' else ['even']
            files=[f'{mode}.{suffix}' for mode in modes]+['notes.md','make.py']
            msg+=f"\n{cap}s elapsed. Base is base.{suffix}. Do NOT edit base. "+(ROOT/(phase+'.txt')).read_text()
        q=cli.session(d,name+phase,msg,j%6,cap,files)
        cli.write(dest,q)
        for f,v in q['watched'].items():
            if f.endswith('.'+suffix):
                label=phase if phase.startswith('base') else f.split('.')[0]
                (SRC/f'{name}{label}.{suffix}').write_text(v)
        print(name,phase,round(q['elapsed'],2),q['status'],list(q['watched']),flush=True)
if __name__=='__main__':
    names=sys.argv[2:] or [a+b for a in 'BCT' for b in 'HEI']
    random.Random(330036).shuffle(names)
    with cf.ThreadPoolExecutor(9) as pool:list(pool.map(trial,zip(names,range(len(names)))))
