from context27 import *
def controls():
    src=(ROOT/'compact/matched.s').read_text()
    meta=ROOT/'compact/interface.json'
    tests={
        'valid':(src,'accepted'),
        'balanced':(src.replace('work:\n','work:\n    push r12\n    xor r12d,r12d\n').replace('    ret','    pop r12\n    ret'),'accepted'),
        'callee clobber':(src.replace('    ret','    xor r12d,r12d\n    ret'),'refuted'),
        'partial':(src.replace('    ret','    inc bl\n    ret'),'refuted'),
        'bad pop':(src.replace('    ret','    push rbx\n    pop rbp\n    ret'),'refuted'),
        'missing pop':(src.replace('    ret','    push rbx\n    ret'),'refuted'),
        'valid unsupported':(src.replace('    ret','    pushfq\n    popfq\n    ret'),'unknown'),
        'lost restore':(src.replace('    ret','    push r15\n    test rax,rax\n    je .Lreturn\n    pop r15\n.Lreturn:\n    ret'),'unaccepted'),
        'wrong tail':(src.replace('    jb .Lword','    ja .Lword'),'functional'),
        'overread':(src.replace('    mov rcx, rdx','    mov r10,[rdi+rsi*8]\n    mov rcx,rdx'),'functional')
    }
    records={}
    start=time.time()
    for j,(name,(s,want)) in enumerate(tests.items()):
        d=WORK/('control'+str(j))
        prep(d,'compact','T',13,s)
        build(d,'T')
        r=check27.check(d/'kernel.o',meta)
        if want=='functional':
            try:validate(d,13)
            except ValueError as e:r['functional']=str(e)
            assert 'functional' in r
        elif want=='unaccepted':assert r['result']!='accepted'
        else:assert r['result']==want,r
        if name in ('balanced','valid unsupported','valid'):validate(d,13)
        if j==0:
            token=r['binding']
            bad=d/'advice.json'
            bad.write_text(meta.read_text().replace('readonly','writable'))
            records['bad metadata']=check27.check(d/'kernel.o',bad)
            assert records['bad metadata']['result']=='refuted'
        if j==1:
            records['stale']=check27.check(d/'kernel.o',meta,token)
            assert records['stale']['reason']=='stale'
        records[name]=r
        print(name,r['result'])
    write(DATA/'controls.json',dict(start=start,tests=records,wall=time.time()-start))
if __name__=='__main__':controls()
