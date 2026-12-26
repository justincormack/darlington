"""Independent, masked per-case audits. One shared review per case."""
from jobs import *
import random
def listingfile(d,k):
    (d/'listing').write_text(''.join(f'{j} {m} {s}\n' for j,m,s in listing(path(k))))
def audit(item):
    stage,k=item
    if (D/"review"/f"{k}.json.gz").exists() or (W/"cli"/("audit"+k)/"events").exists():return
    ids=sorted(cli.read(D/f'proof-{stage}.json.gz'))
    random.Random('review32'+k).shuffle(ids)
    proposals={}
    for i,w in enumerate(ids):
        a=cli.read(D/'jobs'/f'{w}-{stage}.json.gz')
        try:h=json.loads(a['watched']['answer.json'])[k]
        except Exception:continue
        proposals[str(i)]={f:v for f,v in h.items() if f not in ('steps','edges')}
    if not proposals:return
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        cli.write(d/'proposals.json',proposals)
        listingfile(d,k)
        msg=f"""Independent local correspondence review. Only read listing and proposals.json in current directory. No outside files, delegation, changes to inputs. No network. Evaluate each distinct submission against actual listing, name masked, no reference outputs. Decimal PC, jump operands hex, RIP data bytes in comments. Group is offsets {packet(k)}, inclusive. {('Pair count: sum popcount(X[j]^X[j+1]) for 0<=j<m=n-1, n<=131072.' if not k.startswith('Q') else 'Bitmap range scan counting complete u64 words [0,m) starting at x. Understand alternative query decomposition if stated.')} x byte base address, m legal work, i processed, k per step, i%k==0, i+k<=m. Arbitrary u64 accumulator lanes with correct aggregate prefix mod 2^64. Check conditional argument, no prologue/epilogue proof needed. Review register/lane semantics, arithmetic, progress, accesses, flags, exact continuation iff i+2k<=m, carry, constants, register map and cleanup handoff. Candidate proofs supported by automated operand replay where available, judge whether actual map and claims are true. Do not assume automatic replay succeeded. A missing or false premise is OPEN. Expression claims get EXPR at most. Record common obligations and individual disagreements. Write verdict.json with 'ratings' object matching every proposal ID to 'YES' for a sound group, 'EXPR' for substantiated partial arithmetic only, or 'OPEN'. Include 'reasons' (concise evidence and residual review). Budget 150 elapsed seconds from origin (time.monotonic). Finish once saved."""
        a=cli.session(d,'audit'+k,msg,5,150,['verdict.json'])
        a['ids']=ids
        cli.write(D/'review'/f'{k}.json.gz',a)
        print(k,a['elapsed'],a['status'],a['watched'].get('verdict.json','')[:120],flush=True)
def full(k):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        listingfile(d,k)
        spec='u64 worker(x,n) adjacent u64 XOR popcounts, n<=131072, n<2 zero.' if k[0]!='Q' else 'void work(x,n,q,m,out,scratch) per-query u32 counts of set bits [lo,hi) with ordered endpoints <=64*n, passed as u32 pairs, n,m<=8192. No scratch.'
        msg=f"""Whole-function correspondence argument for x86-64-v3 SysV {spec} Only read listing in current directory, no other files or agents. Decimal offsets, hex jump operands. x readable u64[n], natural alignment, disjoint buffers. No writes except required output and <=4096 stack. Develop explicit argument on actual emitted instructions entry to return. Main vector group {packet(k)}. State exactly the local group result needed, conditional if you cannot establish it, derive header from prelude incl linked constants, carry, loads, accumulators, progression, flags, short cases, tails, output and ABI. Write proof.txt within 120s (elapsed = time.monotonic minus origin). Start with YES for complete, CONDITIONAL for residual obligations, or OPEN. No testing by sample. Include specific reasoning."""
        a=cli.session(d,'full'+k,msg,6,120,['proof.txt'])
        cli.write(D/'full'/f'{k}.json.gz',a)
        print(k,a['elapsed'],a['status'],a['watched'].get('proof.txt','')[:80],flush=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as ex:
        if sys.argv[1]=='full':list(ex.map(full,sys.argv[2:]))
        else:list(ex.map(audit,[(s,k) for s in sys.argv[1:] for k in cli.read(D/'stages.json')[s]]))
