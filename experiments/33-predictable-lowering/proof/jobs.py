"""One isolated launch per packet and condition."""
from deliver import *
specs={
'B':"""void work(const uint64_t*x,size_t n,const uint32_t*q,size_t m,uint32_t*out,uint32_t*scratch). n,m<=8192. Each q[2u],q[2u+1] gives 0<=lo<=hi<=64*n. out[u] counts set bits [lo,hi) of little-endian qwords. Ignore scratch, no writes except outputs and private stack. Account for actual scan phase incl any seeds or partial corrections. The local unit is the vector step counting complete words (including any subsequently corrected).""",
'C':"""struct {uint64_t count,sum;} work(const uint64_t*x,size_t n,uint64_t*out), n<=131072. Keep odd words in order in out, return their count and sum mod 2^64. Full n slots available. Arbitrary suffix, preserve committed prefix. Prove the order of every selected lane for all masks using actual data bytes and justify any masked terms, cursor and sum.""",
'T':"""uint64_t work(const uint64_t*x,size_t n), n<=131072, sum over all adjacent pairs popcount(x[i] XOR x[i+1]), empty sum=0. Include the actual helper. Check live values across calls."""
}
def instructions(k,c):
    rg=read('cases/'+k)['region']
    return f"""x86-64-v3 little endian SysV. All buffers disjoint, natural alignment only, capacities exactly as specified, nonwrapping, usual valid private stack, <=4096 bytes total stack depth incl helper, no heap. {specs[k[0]]}
listing gives Intel syntax, decimal PCs relative to work with direct targets also DECIMAL; RIP comments give linked hex address and bytes in increasing address order, up to 128 bytes for LEA. Designated recurring region inclusive {rg}. Establish the conditional GROUP from arbitrary incoming state satisfying a precisely stated legal header map. State a realizable recurring phase. Prove every needed register and lane binding, constants, all memory extents and effects, prefix accounting (arbitrary incoming qword lanes with correct aggregate modulo 2^64, or justify tighter bounds), carry or reload, progress, flags, exact continuation condition and handoff to actual consumer. Derive all necessary relationships; no invented assumptions. Local result need not prove entry or cleanup. """+('Also prove FUNCTION including entry establishing the invariant, all paths, short cases, tails, termination, actual return, memory, ABI and resources.' if k[0]=='T' or c=='F' else 'Stop at group scope.')
def files(k,c):
    p=read('cases/'+k)
    files={'listing':present(p['decoded'][0][1])}
    if c in 'PC':files['virtual']=p['mir']
    if c=='C' and p['cert']:files['checked']=p['cert']['effect']
    return files
def answer(k,c):
    name=k+c
    prompt="""Independent proof. Read only supplied files in current directory. No other files, agents or network. Do not change inputs. If present, virtual contains compiler virtual registers before allocation, hints only. If present, checked gives an independently checked conditional theorem usable for its exact operation. """
    prompt+=instructions(k,c)
    limit=130 if c=='F' else 100
    prompt+=f""" Write proof.txt, concise but explicit derivation naming the actual registers, state all gaps. Start with GROUP YES or GROUP OPEN. Separate FUNCTION if requested. Save before {limit}s elapsed (time.monotonic() minus number in origin). Finish when saved."""
    session('answers/'+name,files(k,c),prompt,limit,'proof.txt')
def session(key,fs,prompt,limit,dest,ids=None):
    f=D/(key+'.json.gz')
    assert not f.exists()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for n,v in fs.items():(d/n).write_text(v)
        a=cli.session(d,key.replace('/','-'),prompt,int(cli.sha(key)[:3],16)%7,limit,[dest])
        if ids:a['order']=ids
        write(key,a)
        print(key,a['elapsed'],a['status'],a['changed'],list(a['watched']),flush=True)
def conditions(k):return 'RPCF' if k[0]=='B' else 'RPF' if k[0]=='C' else 'RP'
def review(k):
    proposals={}
    order=list(conditions(k))
    random.Random('33audit'+k).shuffle(order)
    for i,c in enumerate(order):
        p=read('answers/'+k+c)['watched'].get('proof.txt')
        if p:proposals[str(i)]=p
    fs=files(k,'R')
    fs['proofs.json']=json.dumps(proposals,indent=1)
    msg="""Independent masked review. Read only listing and proofs.json here, no network or other agents or changes to inputs. Check each argument against actual instructions, no credit for missing or false premises. Some submissions target only GROUP; mark function NA if absent. """
    msg+=instructions(k,'F')
    msg+=""" Do not assume automated support. For the exact VPSHUFB operation a conditional lemma about a table of nibble counts indexed by bytes <16 is valid, but must verify actual premises and operands. Write verdict.json with 'ratings' mapping each proposal ID to [group, function], where group is YES, EXPR (arithmetic only) or OPEN and function YES, OPEN or NA. Include 'reasons' with specific evidence per ID, plus 'audit' with findings and rough seconds per obligation (decoding, premises, lane/expression and any checked application, memory, progress/handoff, full function). 160s cap from origin (time.monotonic), save before then."""
    session('review/'+k,fs,msg,160,'verdict.json',order)
def phases():
    rng=random.Random(33061)
    groups=[[(k,c) for k in keys for c in conditions(k) if c!='F'],[(k,'F') for k in keys if k[0]!='T']]
    for group in groups:rng.shuffle(group)
    return sum(groups,[])
if __name__=='__main__':
    with cf.ThreadPoolExecutor(9) as pool:
        if 'authors' in sys.argv:
            list(pool.map(lambda arg: answer(*arg),phases()))
        else:list(pool.map(review,keys))
