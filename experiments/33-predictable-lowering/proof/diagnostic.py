"""Post-release common diagnostic. Never used in author packets or masked review."""
from deliver import *
sys.path.append(str(K.parent))
import verify
def adapted():
    # Retain the original code and expose the two deltas.
    v=(K.parent/'verify.py').read_text()
    v=v.replace('env=dict(i=i,m=m,x=x)','s0=z.Int("s"); env=dict(i=i,m=m,x=x,s=s0)')
    v=v.replace('pre=[i>=0','pre=[s0>=0,s0+m<=8192,8*s0<=x,i>=0')
    v=v.replace('(x,z.IntVal(800))','(s0,z.IntVal(0)),(x,z.IntVal(800))')
    g={}
    exec(compile(v,'verify33','exec'),g)
    path=W/'kernel'
    path.mkdir(exist_ok=True)
    for f in [K.parent/'Group.lean',K.parent/'contract.md',K/'Pop32.lean']:
        (W/f.relative_to(K.parent)).write_bytes(f.read_bytes())
    p=(K/'check.py').read_text().replace('def start (x :','def start (_x :')
    p=p.replace("BUILD = HERE.parents[2] / '.lake/e32/kernel'",'BUILD = HERE')
    checker=path/'check.py'
    checker.write_text(p)
    return g['verify'],cli.sha(v),checker
def maps(k):
    regs={'BH':dict(rdi='x-8*s',r14='i+s',rbx='m-i'),
        'BE':dict(r12='x-8*s',r14='i+s',rax='m-i'),
        'BI':dict(rdi='x-8*s',rbx='i+s',r14='s+4*(m//4)')}[k]
    const={'ymm'+str(j+(3 if k=='BE' else 0)):tag for j,tag in enumerate(['mask','lut','zero'])}
    return dict(regs=regs,k=4,acc=['ymm0' if k=='BE' else 'ymm3'],const=const,carry=None)
def run(k,p,checker,check,vhash,old,alloc=False):
    if alloc:
        f=file(k,p).parents[1]/(k+'allocRb')/f'{p}.so'
        start,stop=region(k,decode(f)[1])
        if k=='BE':
            begin=time.monotonic()
            run=subprocess.run([sys.executable,checker,f,'--symbol','work','--scan','--start',str(start)],
                               text=True,capture_output=True)
            obs=json.loads(run.stdout)
            assert run.returncode and obs['reason']=='not register'
            if old:assert old==obs
            print(k,p,obs)
            return dict(record=obs,lean=time.monotonic()-begin)
        m=dict(k=4,carry=None)
        if k=='BH':
            m.update(regs=dict(rdi='x-8*s',rcx='i+s',rax='m-i'),acc=['ymm3'],
                     const=dict(ymm4='lut',ymm5='mask',ymm6='zero'))
        else:
            m.update(regs=dict(rdi='x-8*s',rax='i+s',rcx='s+4*(m//4)'),acc=['ymm1'],
                     const=dict(ymm3='lut',ymm4='mask',ymm5='zero'))
    else:
        f=file(k,p)
        start,stop=read('cases/'+k)['region']
        m=maps(k)
    begin=time.monotonic()
    try:
        verify.verify(f,start,stop,False,m)
        raise AssertionError('Unexpected original success')
    except KeyError as e:assert str(e)=="'s'"
    for i,op in verify.decode(f)[0].items():
        if not start<=i<=stop:continue
        for j,o in enumerate(op.operands):
            if o.type==cs.CS_OP_REG and m['const'].get(op.reg_name(o.reg).replace('xmm','ymm'))=='lut':
                assert (j,op.mnemonic)==(1,'vpshufb')
    res=check(f,start,stop,False,m)
    t=time.monotonic()
    path=W/(k+str(p)+'.json')
    if old:cli.write(path,old['cert'])
    obs=json.loads(output(sys.executable,checker,f,'--symbol','work','--scan','--start',str(start),
        '--replay' if old else '--emit',path))
    cert=cli.read(path)
    assert [start,stop,4]==[obs['start'],obs['end'],obs['k']]
    assert ['ymm'+str(r) for r,t0 in cert['derivation']['out']]==m['acc']
    assert cert['image']['binary']==h(f)
    row=dict(link=h(f),verify=vhash,header=m,cert=cert,symbolic=res)
    if old:assert row==old
    print(k,p,'verified',flush=True)
    return dict(record=row,symbolic=t-begin,lean=time.monotonic()-t,phases=obs)
if __name__=='__main__':
    check,vhash,checker=adapted()
    for k in keys[:3]:
        for p in [0,32]:
            alloc='alloc' in sys.argv
            name='diagnostic/'+k+('alloc' if alloc else '')+str(p)
            collect='collect' in sys.argv
            row=run(k,p,checker,check,vhash,None if collect else read(name)['record'],alloc)
            if collect:write(name,row)
