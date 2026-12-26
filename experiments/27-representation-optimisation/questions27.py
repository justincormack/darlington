"""Secondary independent code-reading study. One response per arm and task."""
from launch27 import *
SECONDS=45
QUESTIONS={
'compact':'''A. This starter writes each output slot exactly once when n>0.
B. It reads no input when n=0.
C. Its mathematical sum (before reduction) always fits in u64.
D. This starter's actual output stores would fit even if a future caller only provided space for the final count.
E. A rewrite storing each input unconditionally at the current count, advancing count only on keep, would still fit under that weaker guarantee.
F. Under today's contract, a full four-word store at the current count on entry to each full four-word group fits if count is the number emitted so far.''',
'bitmap':'''A. Work on a repeated query shares the prior query's population count in this starter.
B. The legal empty range [64*n,64*n) causes a read of x[n].
C. Returning low-prefix(hi)-low-prefix(lo) alone is sufficient for endpoints in the same word, where low-prefix counts bits below the endpoint in its word.
D. The range [1,2) can have more than one bit set.
E. The final count always fits in u32.
F. This starter's actual memory accesses would still fit if a future caller provided a non-null scratch pointer with zero slots.'''}
ANSWERS={'compact':'NYNYNY','bitmap':'NNYNYY'}
def ask(job):
    t,a,c=job
    sample=message(t,a,'L',1,c).splitlines()
    prompt=f"""Read-only exercise with a {SECONDS} second limit. Use only supplied files. Do not edit, search externally or delegate.
Read kernel.{EXT[a]} with this contract. {sample[1]}
{sample[3]}
Answer about the provided source before optimisation, distinguishing its behaviour from the API promises. Reply with six Y/N letters on one line (Y means always true, N false), then one short reason or counterexample for each and the main loop invariant.
{QUESTIONS[t]}"""
    k=t+'-Q'+a
    path=DATA/(k+'.json.gz')
    assert not path.exists()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        prep(d,t,a)
        r=session(d,k,prompt,c,SECONDS,[])
    write(path,r)
    print(k,r['status'],flush=True)
    assert r['thread'] and not r['changed']
def groups():
    return [[('compact',a,c) for a,c in zip('THAS',[6,5,7,4])],
            [('bitmap','A',7),('bitmap','M',4),('compact','M',6),('bitmap','H',5)]]
if __name__=='__main__':
    for g in groups():
        with cf.ThreadPoolExecutor(4) as p:list(p.map(ask,g))
