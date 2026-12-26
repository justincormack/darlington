"""Conservative linked fingerprints. Follow direct edges in kernel.o sections."""
from context27 import *
from collections import Counter

def fingerprint(d):
    run(d,'cc','-no-pie','pad.s','kernel.o','driver.o','abi.o','-o','mapped','-Wl,-Map=test.map')
    assert (d/'program').read_bytes()==(d/'mapped').read_bytes()
    text=(d/'test.map').read_text()
    ranges=[(n,int(p,16),int(z,16)) for n,p,z in re.findall(
        r'^\s*(\.(?:text|rodata)\S*)\s+(0x[\da-f]+)\s+(0x[\da-f]+) kernel.o$',text,re.M) if int(z,16)]
    def inside(pc):return any(n.startswith('.text') and p<=pc<p+z for n,p,z in ranges)
    entry=int(next(l.split()[0] for l in run(d,'nm','program').splitlines() if l.endswith(' T work')),16)
    assert inside(entry),ranges
    code=run(d,'objdump','-d','--insn-width=16','-Mintel','program')
    body={}
    for l in code.splitlines():
        m=re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*(.*)',l)
        if m and inside(int(m[1],16)):
            body[int(m[1],16)]=(len(m[2].split()),' '.join(m[3].split()))
    todo=[entry]
    seen,edges,external=set(),{},[]
    while todo:
        p=todo.pop()
        if p in seen:continue
        seen.add(p)
        length,ins=body[p]
        op=ins.split()[0]
        if op in ('ret','ud2','int3'):continue
        if op.startswith(('j','call','loop')):
            target=re.search(r'^\S+ ([0-9a-f]+) <',ins)
            if target and inside(int(target[1],16)):
                edges[p]=int(target[1],16)
                todo.append(edges[p])
            else:external.append(ins)
            if op=='jmp':continue
        todo.append(p+length)
    idx={p:i for i,p in enumerate(sorted(seen))}
    norm=[]
    for p in idx:
        ins=body[p][1]
        if p in edges:
            ins=ins.split()[0]+' @'+str(idx[edges[p]])
        elif 'rip' in ins:
            target=re.search(r'# ([0-9a-f]+)',ins)
            if target:
                pc=int(target[1],16)
                addr=next(((i,pc-start) for i,(_,start,z) in enumerate(ranges) if start<=pc<start+z),None)
                if not addr:addr=('merged',pc)
                ins=re.sub(r'\[rip[^\]]+\].*','[local %s]'%(addr,),ins)
        norm.append(ins)
    data=run(d,'objdump','-s','kernel.o')
    consts='\n'.join(t for t in data.split('Contents of section ') if t.startswith('.rodata'))
    ops=dict(Counter(i.split()[0] for i in norm))
    return dict(ranges=ranges,entry=entry,external=external,ops=ops,n=len(idx),size=sum(body[p][0] for p in idx),
                rodata=sum(z for n,p,z in ranges if n.startswith('.rodata')),constants=consts,
                linked='\n'.join(f'{p:x}: {body[p][1]}' for p in idx),
                graph=sha(repr((norm,consts)).encode()),bin=sha((d/'program').read_bytes()))

if __name__=='__main__':
    for task in ['compact','bitmap']:
        for arm in 'HMA':
            with tempfile.TemporaryDirectory() as path:
                d=Path(path)
                prep(d,task,arm)
                build(d,arm)
                print(task,arm)
                for pad in [0,32]:
                    link(d,pad)
                    g=fingerprint(d)
                    print(g['n'],g['size'],g['ops'],g['entry']%64,g['graph'][:8],g['external'])
