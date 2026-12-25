"""Rooted x86-64 graph up to the common runtime ABI. Keep local branch offsets."""
from common import *
def inspect(d,count):
    nm=run(d,'nm','-S','--defined-only','bench')
    syms={}
    constants={k:sha(v) for f in d.glob('*.c') for k,v in re.findall(r'static const lean_ctor_object (\w+)_value = (.*)',f.read_text())}
    for l in nm.splitlines():
        p=l.split()
        if len(p)==4 and p[2].lower()=='t' and (p[3].startswith(('l_','_init_l_')) or re.fullmatch('scan[0-9]+',p[3])):
            syms[p[3]]=int(p[0],16),int(p[1],16)
    lo=min(a for a,b in syms.values())
    hi=max(a+b for a,b in syms.values())
    dump=run(d,'objdump','-d','--no-show-raw-insn','-Mintel',f'--start-address={lo}',f'--stop-address={hi}','bench')
    body={}
    key=None
    for l in dump.splitlines():
        head=re.fullmatch(r'[0-9a-f]+ <(.+)>:',l)
        if head:
            key=head[1]
            if key in syms:body[key]=[]
        elif key in syms and (m:=re.match(r'\s*([0-9a-f]+):\s+(.+)',l)):
            a,b=syms[key]
            if int(m[1],16)<a+b:body[key].append(' '.join(m[2].split()))
    def graph(i):
        q=['scan'+str(i)]
        norm=[];indirect=[];deps=set()
        def resolve(m):
            n,offset=m.groups()
            if n in syms:
                if n not in q:q.append(n)
                n='f'+str(q.index(n))
            elif n in constants:n=constants[n]
            else:deps.add(n)
            return '<'+n+(offset or '')+'>'
        for key in q:
            seq=[]
            for l in body[key]:
                if re.match(r'(call|jmp) ',l) and '<' not in l:indirect.append(l)
                l=re.sub(r'\[rip[+-]0x[0-9a-f]+\]','[rip]',l)
                seq.append(re.sub(r'[0-9a-f]+ <([^+>]+)(\+0x[0-9a-f]+)?>',resolve,l))
            norm.append(seq)
        return dict(hash=sha(repr(norm)),size=sum(syms[n][1] for n in q),deps=sorted(deps),
                    symbols={n:syms[n] for n in q},indirect=indirect)
    return [graph(i) for i in range(count)]
def main():
    from universe import U,engine,compile_src,source
    d=WORK/'all'
    assert sha((d/'bench').read_bytes())==read(DATA/'build.json')['files']['bench']
    rows=inspect(d,len(U)+1)
    write(DATA/'native.json.gz',rows)
    print(len({r['hash'] for r in rows[:-1]}),sum(bool(r['indirect']) for r in rows))
    for i,r in enumerate(rows):
        if i in [0,192,193,196,197,200]:print(i,r['size'],r['deps'][:4])
    out=[]
    for n,x in [('aaa',1),('bbb',1),('ccc',2)]:
        d=WORK/n
        engine(d)
        src=f"""import Engine
@[noinline] def {n} (xs : Words) := xs.push {x}
def unused (xs : Words) := xs.push {ord(n[0])}
def worker : Kernel := fun xs _ _ => {n} xs
"""
        compile_src(d,src,['worker'])
        out.append(inspect(d,1)[0])
    write(DATA/'controls.json',out)
    assert out[0]['hash']==out[1]['hash']!=out[2]['hash']
if __name__=='__main__':main()
