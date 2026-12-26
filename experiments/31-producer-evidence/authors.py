"""Separate implementation and pre-build record timestamps."""
from build import *
import os,time,concurrent.futures as cf,tempfile
sys.path.insert(0,str(R.parent/'23-property-discovery'))
import session as cli
cli.WORK=W
assign={'P1':('rs','simple forward scalar loop carrying last word'),
        'H1':('S','scalar forward loop reloading both words, use an index'),
        'P2':('ll','two-pair unroll using reloaded overlap and separate scalar tail'),
        'H2':('S','two-pair unroll carrying the last word, separate scalar tail'),
        'P3':('rs','four-pair unroll, carry the previous word between groups and clean up leftovers'),
        'H3':('S','four-pair unroll reloading the overlap. Use a scaled count of two-word groups and a scalar tail'),
        'PT':('rs','straight scalar forward loop'),
        'HT':('S','two-word unroll using advancing pointers and a scalar tail')}
assign.update({k.replace("P","R"):assign[k] for k in ("P1","P3","PT")})
freeze="""from pathlib import Path
import sys,time
p=Path(sys.argv[1])
q=Path('saved.'+p.suffix[1:])
with q.open('xb') as f:f.write(p.read_bytes())
Path(q.name+'.time').write_text(str(time.monotonic()-float(Path('origin').read_text())))
"""
def one(k):
    ext,form=assign[k]
    task=('uint64_t worker(const uint64_t*x,size_t n), n<=131072. Return sum of popcount(x[j-1]^x[j]) for 1<=j<n (zero n<2), m=max(n-1,0).'
          if k[-1]!='T' else 'void worker(const uint64_t*x,size_t n,uint32_t*y), n<=8192. Write y[0]=0 then y[j+1]=y[j]+popcount(x[j]), disjoint scratch n+1 arbitrary initial u32. m=n.')
    msg=f"""Independent implementation experiment. Work ONLY in this current directory. No other files outside, no compiler, no other agents, no builds, runs or feedback. Implement {task} SysV x86-64-v3 PIC leaf, ordinary alignment, no input outside n words even if n=0. No heap, no calls, max stack 4096. Aim fast scalar POPCNT. Write worker.{ext} ({'rustc --edition=2021 -Copt-level=3 #[no_mangle] unsafe extern "C" plain pointers' if ext=='rs' else 'clang-19 O3 hand LLVM IR' if ext=='ll' else 'GNU .intel_syntax noprefix .globl worker .type worker,@function .size worker,.-worker'}). Assigned {form}. Public helpers base.S and dev.S are examples. oracle.py for reference. No evidence/annotations in source.
Within 180 seconds run python3 freeze.py worker.{ext} once to freeze source. THEN take at most 60 additional seconds to record logical invariant(s) only, no registers. Write facts.json as JSON list one object per loop including cleanup loops, e.g. [{{"k":2,"counter":["(m-i)//2","m%2"],"carry":["word"],"cleanup":["m%2"],"other":["x+8*i","sum"]}}]. k is completed transitions (or bitmap words) per iteration. i is total completed at loop header. 'sum' means running prefix, 'word' is x[i]. Use empty lists where irrelevant. Include meaningful equalities as RHS strings in terms of x,y (integer base addresses), n,m,i,+,-,*,//,%,parentheses, decimal constants. No prose or labels. Run python3 freeze.py facts.json once, then immediately finish. Timestamp origin in file origin via time.monotonic()."""
    if k.startswith('R'):
        msg+=' IMPORTANT: ordinary Rust only. Use u64::count_ones. No inline assembly, explicit intrinsics, volatile operations, or compiler barriers.'
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for s in ['base.S','dev.S']:(d/s).write_bytes((R/'src'/s).read_bytes())
        (d/'freeze.py').write_text(freeze)
        (d/'oracle.py').write_text('def pairs(x):return sum((a^b).bit_count() for a,b in zip(x,x[1:]))\ndef bitmap(x):\n s=[0]\n for a in x:s.append(s[-1]+a.bit_count())\n return s\n')
        q='saved.'+ext
        a=cli.session(d,'author'+k,msg,list(assign).index(k)%4,240,[q,q+'.time','saved.json','saved.json.time'])
        cli.write(D/'authors'/f'{k}.json.gz',a)
        v=a['watched']
        print(k,a['status'],a['elapsed'],list(v),a['usage'],flush=True)
        if q in v:(R/'src'/f'{k}.{ext}').write_text(v[q])
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(one,sys.argv[1:]))
