from context27 import *
LIMIT=84
EARLY=42
ASSIGNMENTS=[('bitmap',a,v) for a in 'HAM' for v in 'DL']+[('compact',a,v) for a in 'HAMST' for v in 'DL']
def plan():
    rng=random.Random(271726)
    for b in [1,2,3]:
        jobs=rng.sample(ASSIGNMENTS,len(ASSIGNMENTS))
        for i in range(0,len(jobs),4):
            yield [(t,a,v,b,cpu) for (t,a,v),cpu in zip(jobs[i:i+4],rng.sample(range(4,8),4))]
def key(t,a,v,b,cpu):return f'{t}-{a}{v}{b}'
def message(t,a,v,b,cpu):
    x=EXT[a]
    task={'compact':'''Stable compaction and sum. work(x: readonly u64*, n: usize, out: u64*) returns two u64 in order count (rax) and wrapping sum (rdx). Keep odd words (low bit 1) in original order with duplicates. Write them to the prefix of out, which has capacity n. Tail slots may be overwritten but never write beyond n or read outside input. n=0..131072. Timings average over four classes of about 32k words each, independent random odd fractions 50%, 4%, 96% and clustered 64 odd/64 even.''',
    'bitmap':'''Batched bitmap range counts. work(x: readonly u64*, n: usize, q: readonly u32*, m: usize, out: u32*, scratch: u32*) returns void. For j<m compute number of set bits of x in half-open bit range [q[2*j],q[2*j+1]) into out[j], in order. Little-endian bit numbering within words. n=0..8192 words, m=0..8192 ranges, endpoints ordered inside [0,64*n]. Input may contain repeated, empty, overlapping, unaligned ranges. Scratch holds n+1 u32 writable per call, initial contents unspecified, no cross-call state. Out capacity m. Timings average four classes of about 1024 queries over 2048 words with random long, short, word-aligned and repeated ranges. Include preprocessing in work.'''}[t]
    activity='''Discovery. Implement a materially different algorithm or traversal. Only structural changes score. ''' if v=='D' else '''Local refinement only. Keep the algorithm, traversal strategy and layout fixed. '''
    activity+=('''Current algorithm is direct per-element emission in one traversal. Explicit grouped decisions (block classification and mask-driven emission), a new pass or a data-dependent switch between strategies are structural. Mere unrolling, instruction substitution, branchless stores, loop SIMD without a new grouped decision scheme and scheduling are local.''' if t=='compact' else '''Current algorithm independently scans each query with word popcounts and partial ends. A shared index, reuse across queries or a different traversal across queries is structural. Unrolling, bounds, vectorisation, bit manipulation and scheduling within an independent scan are local.''')
    if v=='R':
        task=task.replace('Keep odd words (low bit 1)','Keep EVEN words (low bit 0)').replace('odd fractions','odd fractions')
        activity='''Maintenance and repair. Starter implements the old odd predicate and contains a caller-preservation bug after a changed fast path. Diagnose the bug, fix it and implement the new even predicate. Keep the interface and direct traversal. Briefly explain the failure and fixed invariant in the final response.'''
    lang={'rs':'Rust no_std. Core intrinsics allowed, no assembly, external dependencies or panic paths.','ll':'Textual LLVM IR. Intrinsics allowed, no assembly or external dependencies.','s':'Handwritten GNU Intel syntax x86-64 assembly. No generating replacement assembly by compiling another language.'}[x]
    info={'S':'See interface.json and roles.md. Structural notes are advisory.','T':'See interface.json and roles.md. The register and stack checker must accept each nomination.'}.get(a,'')
    return f"""Independent native optimisation session. Use only supplied folder, no outside data, network or delegation. Hard limit {LIMIT} seconds from launch incl tool time. Check python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'. Early checkpoint {EARLY}s. Edit kernel.{x} only and your own scratch files. {lang}
{task}
{activity}
Use Linux x86-64 System V ABI, x86-64-v3 (AVX2/BMI2/POPCNT, no AVX512), compiler -O3. All pointers non-null, disjoint, aligned to their element size only. Preserve callee-saved registers and stack, no heap/global state or calls outside your implementation except ordinary memcpy/memset/memmove. At most 4KiB stack. Never special-case test inputs or seeds. {info}
Run python3 bench27.py promptly on each proposed solution. Only completed recorded attempts count. It builds kernel.o and program, tests and reports ns per call. Minimise geometric mean time across four classes vs the supplied starting implementation (baseline.txt on optimisation tasks). Best eligible public score by each checkpoint is nominated automatically with supplied start as fallback on optimisation tasks. Avoid changing the ABI or editing any supplied files besides kernel.{x}. Keep time for final submission before timeout."""
def packet(d,t,a,v,b,cpu):
    prep(d,t,a,101+b)
    f=d/('kernel.'+EXT[a])
    if v=='R':
        f.write_text(f.read_text().replace('    test rsi, rsi','    xor r12d, r12d\n    test rsi, rsi'))
        run(d,'cc','-O3','-march=x86-64-v3','-DCOMPACT','-DODD=0','-c','driver.c','-o','driver.o')
    return f
def run_one(job):
    t,a,v,b,cpu=job
    k=key(*job)
    dst=DATA/(k+'.json.gz')
    assert not dst.exists()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        begin=time.time()
        f=packet(d,*job)
        starter=f.read_text()
        baseline=None
        if v!='R':
            taskset=['taskset','-c',str(cpu)]
            build(d,a)
            validate(d,101+b)
            raw=run(d,*taskset,'./program','5',str(101+b))
            baseline=[[int(v) for v in row.split()] for row in raw.splitlines()]
            (d/'baseline.txt').write_text(str(times(baseline)))
            for z in ['program','pad.s','kernel.o']:(d/z).unlink()

        r=session(d,k,message(*job),cpu,LIMIT,[f.name])
        r.update(job=job,prepStart=begin,starter=starter,baseline=baseline,attempts=[])
        if (d/'attempts').exists():
            for l in (d/'attempts').read_text().splitlines():
                try:r['attempts'].append(json.loads(l))
                except ValueError:r['truncated']=True
        write(dst,r)
        print(k,r['status'],len(r['attempts']),flush=True)
        if not r['thread'] or r['status'] not in (0,-9):raise RuntimeError(k)
def waves():
    return list(plan())+[[('compact','S','R',1,5),('compact','T','R',1,7)]]
def manifest():
    jobs=waves()
    files=[ROOT/p for p in ['abi.s','bench27.py','driver.c','context27.py','check27.py','launch27.py','protocol.md']]
    files+=list((ROOT/'compact').iterdir())+list((ROOT/'bitmap').iterdir())+[ROOT.parent/'23-property-discovery/session.py']
    return dict(jobs=jobs,limit=LIMIT,early=EARLY,hashes={str(f.relative_to(ROOT.parent)):sha(f.read_bytes()) for f in files},
      prompts={key(*j):sha(message(*j).encode()) for row in jobs for j in row},host=run(ROOT,'uname','-srvmo'),
      compilers=[run(ROOT,*cmd) for cmd in [('rustc','-vV'),(command('ll')[0],'--version'),('cc','--version'),('codex','--version')]])
if __name__=='__main__':
    what=sys.argv[1]
    if what=='freeze':write(DATA/'manifest.json',manifest())
    if what=='search':
        assert json.loads(json.dumps(manifest()))==read(DATA/'manifest.json')
        for n,wave in enumerate(waves()):
            print(n,time.strftime('%T'),flush=True)
            with cf.ThreadPoolExecutor(4) as p:list(p.map(run_one,wave))
