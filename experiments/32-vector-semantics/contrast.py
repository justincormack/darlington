"""With/without a prechecked projected vector step. Use new width and cursor."""
from measure import *
def run(item):
    name,rule=item
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        f=build.W/'3/0.so'
        cli.write(d/'T.json',listing(f))
        a,b=loops(decode(f)[0])[0]
        cli.write(d/'cases.json',{'T':dict(start=a,end=b,mode='pair')})
        msg=(R/'task.md').read_text()+"""
120s. Give a direct proof. This is a linked diagnostic fragment with entry and cleanup omitted. State only the local map. Incoming carry ymm0 lane 3, accumulated prefix ymm4, constants ymm1/2/3 as shown in preamble. Only rdi,rsi and those vectors are live. Explain the lane derivation and all scalar obligations. """
        if rule:msg+=rule
        q=cli.session(d,name,msg,int(name[-1])*2-int(bool(rule)),120,['answer.json'])
        cli.write(D/'contrast'/f'{name}.json.gz',q)
        print(name,q['elapsed'],q['status'],list(q['watched']),flush=True)
if __name__=='__main__':
    scale(3)
    r=kernel('T',build.W/'3/0.so',0)
    assert r['result']=='expression',r
    cli.write(D/'lean-contrast.json.gz',r)
    rule="""You may invoke the following independently Lean-checked lane result on these exact projected vector instructions. Given the designated constants and carry, and the three actual loads supplying x[i+1..i+12] in order, each lane t=0..3 of ymm4 gains the sum of popcounts of x[i+j] xor x[i+j+1] for j=t,t+4,t+8 mod 2^64, high lane of ymm0 becomes x[i+12], and the constants are unchanged. Address and scalar obligations are yours."""
    with cf.ThreadPoolExecutor(4) as pool:list(pool.map(run,[('direct1',''),('rule1',rule),('rule2',rule),('direct2','')]))
