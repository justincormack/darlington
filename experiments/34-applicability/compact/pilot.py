import ctypes as c
import os, time, subprocess as sp, random, csv, statistics as st, sys, resource, signal
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
assert __debug__
resource.setrlimit(resource.RLIMIT_CORE, (0,0))
os.sched_setaffinity(0,{3})
U = c.c_uint64
class Pair(c.Structure):
    _fields_ = [('count',U), ('sum',U)]
def sib():
    return next(line for line in open('/proc/stat') if line.startswith('cpu11 ')).split()[1:4]

def validate(lib, name):
    suffix = Path('../../29-portable-verification/compact/suffix.c').read_text()
    for k in ('strict','packed'):
        f = getattr(lib,k)
        f.restype = Pair
        f.argtypes = [c.POINTER(U),U,c.POINTER(U)]
        for n in range(49):
            for mask in range(16):
                x = [2**64-2-i*2+((mask>>(i%4))&1) for i in range(n)]
                want = [a for a in x if a & 1]
                for offset in (0,1,3):
                    out = (U*(n+offset+1))()
                    p = c.cast(c.byref(out,8*offset),c.POINTER(U))
                    r = f((U*n)(*x),n,p)
                    used = len(want)
                    assert (r.count,r.sum)==(used,sum(want)%(2**64))
                    assert out[offset:offset+used]==want
                    assert not any(out[:offset]+out[offset+(n if k=='packed' else used):])
        # Use the tested worker from this link. Exercise tail and vector inputs.
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            prog = tmp+'/guard'
            sp.run(['cc','-DODD=1','-Dabi='+k,'-x','c','-','-x','none',str(Path(name).resolve()),'-o',prog],
                   input=suffix,text=True,check=True)
            rc = sp.run([prog]).returncode
            assert rc == (0 if k=='strict' else -signal.SIGSEGV)
            print(name,k,'2352 oracle checks passed, suffix rc',rc)

libs = ['./liba.so','./liba2.so']
profiles = [240,200000,240]
with open('pilot.csv','w') as out:
    w = csv.writer(out,lineterminator='\n')
    w.writerow('lib batch seed profile reps order masked_ns full_ns digest sib_ticks'.split())
    for name in libs:
        lib = c.CDLL(name)
        validate(lib,name)
        f = lib.runA
        f.restype = U
        f.argtypes = [c.c_int,c.c_int,U,c.c_int]
        for batch in (418,589):
            rng = random.Random(batch)
            for profile,reps in enumerate(profiles):
                ratios=[]
                for i in range(10):
                    seed=rng.getrandbits(64)
                    first=rng.randrange(2)
                    before=sib()
                    ns,got={},[]
                    for fast in (first,1-first):
                        t=time.perf_counter_ns()
                        v=f(fast,profile,seed,reps)
                        ns[fast]=time.perf_counter_ns()-t
                        got.append(v)
                    assert got[0]==got[1]
                    ticks=sum(int(x)-int(y) for x,y in zip(sib(),before))
                    if i:
                        ratios.append([ns[0],ns[1],ns[1]/ns[0]])
                        w.writerow([name,batch,seed,profile,reps,first,ns[0],ns[1],v,ticks])
                print(name,batch,profile,*map(st.median,zip(*ratios)))
