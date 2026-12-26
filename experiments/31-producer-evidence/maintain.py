"""Independent B/D and source control jobs on automatic misses. Launch incurs inference."""
from score import *
import shutil
submit="""from pathlib import Path
import time,json
from check import *
d=Path('.')
a=json.load(open('map.json'))
t=time.perf_counter()
v=validate(decode('leaf.so'),OP,a)
u=time.monotonic()-float(Path('origin').read_text())
with open('attempts','a') as f:f.write(json.dumps([u,time.perf_counter()-t,a,v])+chr(10))
print(u,v.get('reason','accepted'))
"""
def session(job):
    k,route=job
    phase='auto' if len(k)==2 else 'later'
    data=index(phase+'.json.gz')[k]
    a=data[('C' if route=='D' else 'A') if len(k)==2 else route]
    tag=k+route
    if a['ok']:return
    budget=(300-(capture(k) if route=='D' else 0)) if len(k)==2 else 120
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        shutil.copy(W/k/'0.so',d/'leaf.so')
        shutil.copy(R/'check.py',d/'check.py')
        import z3
        site=str(Path(z3.__file__).parents[1])
        (d/'submit.py').write_text(f"import sys\nsys.path.insert(0,{site!r})\n"+submit.replace('OP,a',repr(op(k))+',a'))
        cli.write(d/'map.json',a['headers'])
        cli.write(d/'automatic.json',[{f:v for f,v in b['batch'][0].items() if f not in ('inputs','binding')} for b in a['attempts']])
        sym=decode(d/'leaf.so')
        (d/'listing').write_text(''.join(f'{i} {p.mnemonic} {p.op_str}\n' for i,p in sym.items()))
        if route in 'DS':
            file=cli.read(D/'manifest.json')[k]['source']
            shutil.copy(R/'src'/file,d/('source.'+file.split('.')[-1]))
        if route=='D':
            cli.write(d/'producer.json',dict(facts=logical(k),author=archive(k)['commands']))
        if len(k)>2:
            prev=index('first.json.gz')[k[:2]][route]
            cli.write(d/'prior.json',dict(ok=prev['ok'],headers=prev['headers']))
            path=D/'jobs'/(k[:2]+route+'.json.gz')
            if path.exists():cli.write(d/'previous.json',cli.read(path)['commands'])
        spec=('pair count S(i)=sum popcount(x[j]^x[j+1]) for 0<=j<i, m=max(0,n-1), n<=131072, return S(m).'
              if op(k)=='pair' else 'bitmap prefix index S(i)=sum popcount(x[j]) for 0<=j<i, m=n<=8192, write u32 y[j]=S(j) at all slots 0..n.')
        prompt=f"""Independent maintenance session. Work ONLY in current directory on this packet. No other files, internet, delegation, or modifications except map.json and optional notes.txt. Budget {budget:.1f}s elapsed from time.monotonic() in origin. Exit early when done or a definite limitation is found. Aim for first submission by 60s if feasible. Need verified loop register map for SysV x86-64-v3 leaf.so worker(x,n[,y]) computing {spec} x points to n u64. i is completed steps, x,y are byte addresses. listing uses decimal offsets, jump operands hex. automatic.json has unsuccessful attempt. May use any supplied records within this packet. No editing code or changing checker. Read check.py if useful. Submit via python3 submit.py (z3 available). You MUST submit to count. Each run archives current map.json and validation. If impossible, explain why and finish promptly.
map.json format decimal offsets for every detected cut {locate(sym)}, e.g. {{"12":{{"k":2,"regs":{{"rax":"sum","rdi":"x+8*i","rsi":"m-i","rdx":"word"}},"where":["i%2"],"stack":[]}}}}. k positive steps consumed per loop back. Include all live register meanings incl handoffs. 'word' means x[i], sum roles jointly equal S(i) mod 2^64, other expressions integers x,y,i,n,m,+,-,*,//,%,parens decimal constants. Optional 'where' list expressions that must equal zero, 'stack' saved register names in push order. No arbitrary facts or edits to validator. Scalar POPCNT fragment only. If unsupported you can stop without a submission. Record only a concise outcome in final message."""
        work=D/'jobs'/f'{tag}.json.gz'
        assert not work.exists()
        q=cli.session(d,tag,prompt,2+list('BDS').index(route),budget-a['wall'],['attempts','map.json','notes.txt'])
        cli.write(work,q)
        print(tag,q['elapsed'],q['status'],q['changed'],len(q['watched'].get('attempts','').splitlines()),flush=True)
if __name__=='__main__':
    os.environ['PATH']=str(Path(sys.executable).parent)+':'+os.environ['PATH']
    jobs=[(k,r) for k in sys.argv[1:] for r in (('DB' if k[1]=='2' else 'BD')+('S' if k in ('H3','P3','R3') else ''))]
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(session,jobs))
