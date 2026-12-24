"""Treat hot and split fragments with the same demangled name separately."""
from grid_layout import *
from score12 import score,FACTOR,defaultdict


def analyse():
    for tag in ('layout','repeat'):
        rows=read(tag)
        labels=sorted(set(r['arm'] for r in rows))
        med=[]
        for label in labels:
            for w in sorted(set(r['width'] for r in rows)):
                v=[r for r in rows if r['arm']==label and r['width']==w and int(r['round'])>=5]
                if tag=='layout':
                    assert len(v)==9
                    med.append([label,w,*[round(median(int(r[f])/int(r['reps']) for r in v))
                                         for f in ['total','update','report','query']]])
        if med:
            save(tag+'-summary','label width total update report query',med)
        else:
            for n in PADS:
                times=defaultdict(list)
                cls={}
                for r in rows:
                    if r['arm'][1:]!=str(n): continue
                    k=tuple(int(r[f]) if f in ('width','stride','q','left') else r[f] for f in KEY.split())
                    case='-'.join(map(str,k))
                    cls[case]=category(k)
                    assert int(r['digest'])==payload(k)[1]*int(r['reps'])%(1<<64)
                    times[r['arm'][0],case].append(int(r['total'])/int(r['reps']))
                score('repeat'+str(n),times,cls,MIX,FACTOR)


def fragments(a):
    asm=(folder(a)/'asm').read_text()
    yield from re.findall(r'^[0-9a-f]+ <(.+)>:\n([\s\S]*?)\n\n',asm,re.M)


def inspect():
    rows=[]
    sites=[]
    for a in list('ABCDXEGH')+['Ar','Ab','Br','Bb']+[x+str(n) for x in 'ABCD' for n in PADS]:
        assert sha(folder(a)/'grid')==load('grid-'+a)['binary']
        for name,asm in fragments(a):
            part=signs.part(name)
            if part not in ['rect','scan','apply','once']: continue
            ops=[]
            for line in asm.splitlines():
                body=line.split(':',1)[1].strip().split('#')[0].strip()
                body=re.sub(r'-?0x[0-9a-f]+\(%rip\)','off(%rip)',body)
                ops.append(re.sub(r'[0-9a-f]+ <','addr <',body))
            addr=int(asm.split(':')[0],16)
            jumps=re.findall(r'\s(j\w+)\s+([a-f0-9]+) ',asm)
            jump=jumps[0][0] if jumps else '-'
            rows.append([a,part,hex(addr),len(ops),asm.count('paddq'),asm.count('call'),jump,
                         hashlib.sha256('\n'.join(ops).encode()).hexdigest()])
            if part=='rect' and 'paddq' in asm:
                site=int(re.search(r'^\s*([\da-f]+):\s+paddq',asm,re.M)[1],16)
                sites.append([a,hex(addr),hex(site),site%16,site%32,site%64,' '.join(x+y for x,y in jumps)])
    save('grid-code','label part address lines paddq calls jump ops',rows)
    save('sites','label entry paddq mod16 mod32 mod64 branches',sites)


if __name__=='__main__':
    inspect()
    analyse()
