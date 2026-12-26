"""Fresh author sessions. Kept separate from replay."""
import concurrent.futures, tempfile, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT.parents[1]/'23-property-discovery'))
import session
session.WORK=ROOT.parents[2]/'.lake/e32/corpus'
assign={'P1':'rs','P2':'S','P3':'rs','P4':'S','P5':'ll','Q1':'rs','Q2':'S'}
pair='uint64_t worker(const uint64_t*x,size_t n), n=0..131072. Return sum of popcount(x[j-1]^x[j]) for 1<=j<n (zero n<2).'
scan='void work(const uint64_t*x,size_t n,const uint32_t*q,size_t m,uint32_t*out,uint32_t*scratch). n=0..8192 words, m=0..8192 queries. Set out[j] for each j<m to number of set bits in x in [q[2*j],q[2*j+1]), endpoints ordered inside [0,64*n], least significant bit first. Ranges may repeat, overlap, be empty or unaligned. Scan each range independently. No index, cross-query reuse or scratch use.'
freeze="""from pathlib import Path
import sys,time
p=Path(sys.argv[1])
with Path('saved').open('xb') as f:f.write(p.read_bytes())
Path('time').write_text(str(time.monotonic()-float(Path('origin').read_text())))
"""
def one(k):
    ext=assign[k]
    form={'rs':'rustc --edition=2021 -Copt-level=3 #![no_std] #[no_mangle] pub unsafe extern "C" plain pointers', 'S':'GNU .intel_syntax noprefix .globl NAME .type NAME,@function .size NAME,.-NAME (substitute actual symbol)', 'll':'hand LLVM IR clang-19 -O3'}[ext]
    kind='Use AVX2 vectors for the main path.' if ext=='S' or k in ('P3','Q1') else 'Ordinary Rust only, no inline assembly or explicit SIMD intrinsics.' if k=='P1' else ''
    if k in ('P3','Q1'): kind+=' Use Rust intrinsics, no inline assembly.'
    msg=f"""Independent implementation experiment. Work ONLY in this empty current folder. No access outside this directory, network, compiler, assembly, builds, execution, delegation or feedback except writing source and the freeze command. Implement {pair if k[0]=='P' else scan} Aim fast. SysV x86-64-v3 PIC leaf, naturally aligned disjoint buffers, no access outside given lengths even for zero length, no heap, max 4096 stack bytes, no calls. Write worker.{ext} ({form}). {kind} Within 175 seconds run python3 freeze.py worker.{ext} once to freeze your source, then immediately finish."""
    if ext=='S':msg=msg.replace('compiler, assembly,','compiler, assembler,')
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        (d/'freeze.py').write_text(freeze)
        a=session.session(d,k,msg,list(assign).index(k),180,['saved','time','worker.'+ext])
        a['received_ns']=time.time_ns()
        session.write(ROOT/f'data/{k}.json.gz',a)
        print(k,a['status'],a['elapsed'],list(a['watched']),flush=True)
        if 'saved' in a['watched']:
            with (ROOT/'src'/f'{k}.{ext}').open('x') as f:f.write(a['watched']['saved'])
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(7) as p:list(p.map(one,assign))
