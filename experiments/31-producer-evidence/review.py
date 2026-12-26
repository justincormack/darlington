"""Independent per-artifact audit with route labels withheld."""
from score import *
def review(item):
    k,m=item
    accepted=[q['headers'] for q in m.values() if q['ok']]
    if not accepted:return
    unique={digest(h):h for h in accepted}
    codes=[decode(W/k/f'{p}.so') for p in [0,32]]
    assert [i.bytes for i in codes[0].values()]==[i.bytes for i in codes[1].values()]
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        cli.write(d/'accepted.json',list(unique.values()))
        (d/'listing').write_text(''.join(f'{i} {p.mnemonic} {p.op_str}\n' for i,p in codes[0].items()))
        task=('adjacent pair XOR popcount: return S(m), m=max(0,n-1), S(i)=sum popcount(x[j]^x[j+1]) over 0<=j<i; n<=131072'
              if op(k)=='pair' else 'bitmap prefix construction: m=n<=8192, write disjoint u32 scratch y[j]=S(j) for every 0<=j<=n where S(i)=sum popcount(x[j]) over 0<=j<i')
        msg=f"""Independent correctness review, only read listing and accepted.json in this directory. No external files or delegation. SysV x86-64-v3 leaf worker(x,n[,y]), x exactly n readable u64 words; {task}. Verify ALL supplied loop register invariants and resulting computation from entry via step through all short/cleanup paths and return. Decoded listing offsets decimal, branch targets hex. At each header k steps fit, 0<=i<=m-k completed, sum roles collectively equal S(i), word = x[i], x and y in expressions are byte addresses, where expressions must be zero. Verify claims including actual consumers, preservation, bounds, widths, flags, ABI. Within 100 s write verdict.txt with first word YES if all correct else OPEN. Brief supporting reasoning and any concerns. No other changes."""
        q=cli.session(d,'review'+k,msg,4+keys.index(k[:2])%3,100,['verdict.txt'])
        q['maps']=list(unique)
        cli.write(D/'review'/f'{k}.json.gz',q)
        print(k,q['elapsed'],q['watched'].get('verdict.txt','')[:90],flush=True)
if __name__=='__main__':
    items=index(sys.argv[1]+'.json.gz').items()
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(review,items))
