"""Independent physical role samples for the designated group, using GDB."""
import json, os, sys, time
from pathlib import Path
MASK=(1<<64)-1

def capture(gdb):
    c=json.loads(os.environ['REGION32'])
    def val(name):return int(gdb.parse_and_eval(name))&MASK
    def go(cmd):gdb.execute(cmd,to_string=True)
    go('set pagination off')
    go('set disable-randomization off')
    go('break *stop32')
    go('run')
    entry=val('entry')
    for name in ('header_hex','branch_hex'):
        go('break *'+str(entry+int(c[name],16)))
    result=dict(entry=entry,x=val('&words')+c['delta']*8,q=val('&q'),out=val('&out'),stops=[])
    while True:
        go('continue')
        addr=val('$pc')
        if addr==val('&stop32'):break
        regs={r:val('$'+r) for r in 'rax rbx rcx rdx rsi rdi r8 r9 r10 r11 r14 r15 rsp eflags'.split()}
        vec=[[val(f'$ymm{j}.v4_int64[{lane}]') for lane in range(4)] for j in range(16)]
        stack=[]
        if c['key']=='P1v':
            data=gdb.selected_inferior().read_memory(regs['rsp']-128,256).tobytes()
            stack=[int.from_bytes(data[j:j+8],'little') for j in range(0,len(data),8)]
        result['stops'].append(dict(pc=addr-entry,regs=regs,vec=vec,stack=stack))
        assert len(result['stops'])<500
    result['return']=val('result')
    go('continue')
    assert val('$_exitcode')==0
    print('STATE32 '+json.dumps(result))

def record():
    from lower import D,ROOT,session,sp,resource
    W=session.WORK
    start=time.monotonic()
    archive=D/'states.json.gz'
    rows=session.records(ROOT/'regions.csv')
    fresh='audit' not in sys.argv
    if fresh:
        sp.run(['gcc','-O1','-g','-no-pie','states.c','-ldl','-o',W/'states'],cwd=ROOT,check=True)
        a=dict(gdb=sp.check_output(['gdb','--version'],text=True).splitlines()[0],driver=session.sha((W/'states').read_bytes()),items=[])
    else:a=session.read(archive)
    for name in ('states.c','states.py','regions.csv'):
        digest=session.sha((ROOT/name).read_bytes())
        assert a.setdefault(name,digest)==digest
    for j,row in enumerate(rows):
        k=row['key']
        task='work' if k.startswith('Q') or k=='vector' else 'worker'
        for v,pad in enumerate(['0','32']):
            binary=W/k/(pad+'.so')
            c=dict(row,n=19 if k=='base' else 67 if k=='vector' else 397+v,delta=2*v,
                   seed=(320032 if task=='work' else 320031)+int(pad),pad=pad,
                   sha=session.sha(binary.read_bytes()))
            assert c['sha']==session.read(D/(k+'.json'))['pads'][pad]
            if fresh:
                t=time.monotonic()
                cmd=['gdb','-q','-nx','-batch','-ex','source states.py','--args',W/'states',
                     binary,task,str(c['n']),str(c['delta']),str(c['seed'])]
                p=sp.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=30,
                    env=dict(os.environ,REGION32=json.dumps(c)))
                snapshots=[json.loads(x[8:]) for x in p.stdout.splitlines() if x.startswith('STATE32 ')]
                assert p.returncode==0 and len(snapshots)==1,(p.stderr,p.stdout[-500:])
                a['items'].append(dict(case=c,obs=snapshots[0],wall=time.monotonic()-t))
            item=a['items'][2*j+v]
            assert item['case']==c
            print(k,pad,len(item['obs']['stops']),flush=True)
            check(c,item['obs'])
    if fresh:
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        a.update(wall=time.monotonic()-start,cpu=time.process_time(),child_cpu=r.ru_utime+r.ru_stime,peak_child_kib=r.ru_maxrss)
        session.write(archive,a)
def check(c,obs):
    n,k,key=c['n'],int(c['k']),c['key']
    x,q,out=obs['x'],obs['q'],obs['out']
    state=c['seed']
    words=[]
    for _ in range(n):
        state^=(state<<13)&MASK
        state^=state>>7
        state^=(state<<17)&MASK
        words.append(state)
    def total(xs):return sum(a.bit_count() for a in xs)
    def bits(rep):return int.from_bytes(bytes(rep)* (32//len(rep)),'little')
    lut=[i.bit_count() for i in range(16)]
    zero,mask,pc,plus,minus=0,bits([15]),bits(lut),bits([4+i for i in lut]),bits([4-i for i in lut])
    lo,hi=73,64*n-11
    a,b=lo//64,(hi-1)//64
    start=0
    extra=0
    scan=key.startswith('Q') or key=='vector'
    if scan:
        want=sum((words[j//64]>>(j%64))&1 for j in range(lo,hi))
        seq=words[a:b] if key=='vector' else words[a+1:b]
        if key=='Q2':
            front=4-((x//8+a+1)%4)
            rear=(x//8+b-1)%4+1
            extra=total(seq[:front])+total(seq[-rear:])
            seq=seq[front:-rear]
    else:
        seq=[u^v for u,v in zip(words,words[1:])]
        want=total(seq)
        if key=='P2':start=63+(-x//8)%4
        if key.startswith('P3'):start=31
    assert obs['return']==want
    m=len(seq)
    stops=obs['stops']
    # P2 and P3 peel one iteration before reaching the steady-state header.
    if start:
        assert stops[0]['pc']==int(c['branch_hex'],16)
        stops=stops[1:]
    assert len(stops)==2*((m-start)//k)>0
    for idx,s in enumerate(stops):
        edge=idx%2
        i=start+k*((idx+1)//2)
        r,v=s['regs'],s['vec']
        assert s['pc']==int(c['branch_hex' if edge else 'header_hex'],16)
        assert r['rsp']==stops[0]['regs']['rsp']
        def regs(**mapping):
            for name,z in mapping.items():assert r[name]==z&MASK,(key,i,name,r[name],z)
        def tables(*pairs):
            for reg,z in pairs:
                assert sum(w<<(j*64) for j,w in enumerate(v[reg]))==z,(key,i,reg)
        def planes(acc,*codes):
            return sum(v[acc])*(1<<len(codes))+sum(total(v[j])<<h for h,j in enumerate(codes))
        if key=='base':
            regs(rdi=x+i*8,rsi=m-i,rdx=words[i])
            value=r['rax']
        elif key=='R1':
            regs(rdi=x,rax=i,rcx=m,r8=m//16*16,rsi=x+128*(m//16),rdx=m%16)
            tables((1,zero),(2,mask),(3,pc))
            assert v[0][3]==words[i]
            value=sum(sum(v[j]) for j in (4,5,6,7))
        elif key=='R3':
            regs(rdi=x,rax=x+8*(i+17),rcx=m%4,r8=m//4%8,rdx=m//4,r9=m//32*8,
                 rsi=x+256*(m//32),r10=m//32*8-i//4)
            tables((1,mask),(2,pc))
            assert v[3][3]==words[i]
            value=sum(v[4])+sum(v[5])
        elif key in ('P1','P1v'):
            regs(rdi=x+8*i,rsi=m-i)
            if key=='P1':
                value=r['rcx']+sum((total(v[j])+total(v[h]))<<w for w,(j,h) in
                                   enumerate(((10,6),(8,5),(7,9),(11,14))))
            else:
                value=r['rax']+sum(total(s['stack'][8*j:8*j+8])<<j for j in range(4))
        elif key in ('P2','P4'):
            regs(rdi=x+8*(i+(key=='P2')),rsi=m-i)
            tables((5,mask),(6,plus),(7,minus))
            if key=='P2':assert r['rdi']%32==0
            value=planes(4,0,1,2,3)+(r['rax'] if key=='P2' else 0)
        elif key.startswith('P3'):
            regs(rdi=x,rsi=n,rcx=m-i-32,rax=x+8*(i+1))
            tables((0,zero),(1,mask),(2,pc))
            value=planes(4,5,6,3)
        elif key.startswith('P5'):
            regs(rdi=x,rsi=n,rdx=m,rax=m//64*64,rcx=m//4*4,r8=i)
            tables((0,pc),(1,mask),(3,zero))
            value=planes(4,7,6,5,2)
        elif key=='vector':
            regs(rdi=x,rdx=q,r8=out,rcx=1,rsi=0,r11=lo,r9=hi,rbx=a,r10=b,r14=a+i)
            tables((0,mask),(1,pc),(2,zero))
            value=sum(v[5])
        elif key.startswith('Q1'):
            regs(rdi=x,rdx=q,r8=out,rcx=1,rbx=b)
            if key=='Q1':regs(r14=x+8*(a+1+i),r11=m-i,rax=0,rsi=lo%64,r9=(-hi)%64,r10=words[a])
            else:regs(r15=x+8*(a+1+i),r14=m-i,rax=1,rsi=0,r9=lo%64,r10=(-hi)%64,r11=words[a])
            tables((0,mask),(1,plus),(2,minus))
            value=planes(4,6,7,5,3)
        elif key=='Q2':
            regs(rdi=x,rdx=q,r8=out,rcx=q+8,rax=x+8*(a+1+front+i),rsi=8*(m-i-64),
                 r11=want-extra-total(seq))
            tables((13,mask),(14,plus),(15,minus))
            assert r['rax']%32==0
            value=planes(4,0,1,2,3)
        assert value&MASK==extra+total(seq[:i]),(key,i,value,total(seq[:i]))
        if edge:
            cf,zf=bool(r['eflags']&1),bool(r['eflags']&64)
            if key in ('P2','P3','P3v','P4','Q2'):more=not cf
            elif key in ('P1','P1v','Q1','Q1v'):more=not (cf or zf)
            elif key=='vector':more=cf or zf
            else:more=not zf
            assert more==(i+k<=m)
if 'gdb' in sys.modules:capture(sys.modules['gdb'])
elif __name__=='__main__':record()
