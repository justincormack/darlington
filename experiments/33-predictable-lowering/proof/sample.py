"""Concrete checks at loop boundaries. No inference from sampling to all inputs."""
import sys,os,json
def observe(gdb):
    def val(expr):return int(gdb.parse_and_eval(expr))%(2**64)
    def go(cmd):return gdb.execute(cmd,to_string=True)
    def regs():return {r:val('$'+r) for r in 'rax rbx rcx rdx rsi rdi rbp rsp r8 r9 r10 r11 r12 r13 r14 r15'.split()}
    k,at=json.loads(os.environ['OBS33'])
    go('set disable-randomization off')
    go('tbreak *loaded')
    go('run')
    entry=val('entry')
    go(f'tbreak *{entry}')
    go('continue')
    assert val('$pc')==entry
    first=regs()
    ret=val('*(unsigned long long*)$rsp')
    go(f'tbreak *{ret}')
    go(f'break *{entry+at}')
    go('continue')
    states=[]
    while val('$pc')!=ret:
        assert val('$pc')==entry+at and len(states)<128
        st=regs()
        if k[0]!='T':
            st['ymm']=[[val(f'$ymm{i}.v4_int64[{j}]') for j in range(4)] for i in range(16)]
        states.append(st)
        go('continue')
    output=[val('result')] if k[0]=='B' else [val('$rax')]
    if k[0]=='C':
        output.extend([val('$rdx')]+[val(f'ys[{i}]') for i in range(min(75,output[0]))])
    print('OBS33 '+json.dumps(dict(first=first,states=states,output=output,final=regs())))
def check(k,obs):
    x=[]
    u=330159
    for _ in range(75):
        u^=u<<13 & (2**64-1)
        u^=u>>7
        u^=u<<17 & (2**64-1)
        x.append(u)
    iff=[j for j in x if j%2]
    out={'T':[sum((a^b).bit_count() for a,b in zip(x,x[1:]))],
         'C':[len(iff),sum(iff)%2**64,*iff],
         'B':[sum((x[i//64]>>(i%64))&1 for i in range(73,75*64-13))]}[k[0]]
    assert out==obs['output']
    assert all(obs['first'][r]==obs['final'][r] for r in 'rbx rbp r12 r13 r14 r15'.split())
    assert obs['final']['rsp']==obs['first']['rsp']+8
    assert len(obs['states'])>1
    return len(obs['states'])
if 'gdb' in sys.modules:observe(sys.modules['gdb'])
elif __name__=='__main__':
    from deliver import *
    if 'capture' in sys.argv:
        output('gcc','-O1','-g','-no-pie',R/'sample.c','-ldl','-o',W/'sample')
    for k in keys:
        a=read('cases/'+k)
        for i,p in enumerate([0,32]):
            path='trace/'+k+str(p)
            f=file(k,p)
            assert h(f)==a['stamp']['links'][i]
            if 'capture' in sys.argv:
                t=time.monotonic()
                rows=output('gdb','-q','-nx','-batch','-ex','source sample.py','--args',W/'sample',f,k,
                    cwd=R,env=dict(os.environ,OBS33=json.dumps([k,a['region'][0]])),timeout=20)
                r,=[json.loads(s[6:]) for s in rows.splitlines() if s.startswith('OBS33 ')]
                write(path,dict(wall=time.monotonic()-t,obs=r,link=h(f),script=h(R/'sample.py'),driver=h(R/'sample.c')))
            row=read(path)
            assert (row['link'],row['script'],row['driver'])==(h(f),h(R/'sample.py'),h(R/'sample.c'))
            print(k,p,check(k,row['obs']))
