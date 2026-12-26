"""Transfer to two fixed 29 links. Fresh independent direct and interpreter attempts."""
from kit import *
C=R.parent/'29-portable-verification/compact'
sys.path.insert(0,str(C))
import blocks
def packet(k):
    o=cli.read(C/'data/checks.json.gz')[k+'-0']['obj']
    return dict(data=o['data'],base=o['base'],rows=blocks.decode(o))
def run(key):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for k in ['packed','strict']:cli.write(d/(k+'.json'),packet(k))
        prompt="""Only work inside this current directory. Do not read outside files or other solutions. Python standard library only, no network, no delegation. Files packed.json and strict.json are linked SysV x86 AVX2 work(rdi=X,rsi=n,rdx=out) returning pair rax=count rdx=sum of retained odd u64, stable order, modular sum. Disjoint naturally aligned nonwrapping readable input and writable output of n<=131072 words. Rows [pc,next pc,op,args] decimal offsets, hex jump targets. Readonly data hex at base. Establish local group 0x401c80 through jb inclusive on arbitrary legal i aligned to 16 with i+16<=n, arbitrary lanes with correct prefix sum, committed output prefix and count. Show header map and initialization, all inputs and outputs, shift and mask, actual RIP table bytes and index, lane order/widening, selected sum, progress, flags, preserved state and handoff. Also address reduction and scalar tails. Evaluate both policies for each: capacity writes permitted vs no writes beyond final count, even transiently. Write argument and any open obligations to proof.md. Time budget 180 elapsed seconds since origin (time.monotonic), save early and finish once saved. """
        if key=='I':prompt+='Use direct reasoning on the listing. May use Python to check data.'
        else:prompt+='Write a reusable symbolic instruction interpreter in derive.py, run it on the vector groups, include results and scope. Can use direct reasoning for scalar and boundaries.'
        q=cli.session(d,'compact'+key,prompt,5 if key=='R' else 6,180,['proof.md','derive.py'])
        cli.write(D/'compact'/f'{key}.json.gz',q)
        print(key,q['elapsed'],q['status'],list(q['watched']))
if __name__=='__main__':
    if 'launch' in sys.argv:
        with cf.ThreadPoolExecutor(2) as pool:list(pool.map(run,'IR'))
    else:
        for k in ['packed','strict']:
            for pad in [0,32]:
                d=cli.read(C/'data/checks.json.gz')[f'{k}-{pad}']
                assert d['cert']==blocks.check(d['obj'],k)
                print(k,pad,d['obj']['binary'],d['guard']['cmd'][-1]['rc'])
        for key in 'IR':
            q=cli.read(D/'compact'/f'{key}.json.gz')
            assert not q['changed']
            for k in ['packed','strict']:
                print(key,k,q['initial'][k+'.json'])
