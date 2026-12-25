"""Packet workloads and independent Python oracle."""
from native import *
import functools,itertools

TASKS=['compact','partition','runs']
LENGTHS={'training':(3061,91),'reserve':(6101,157)}
SEEDS={'training':[321608+193*i for i in range(4)],'reserve':[639208+317*i for i in range(8)]}
MAX=(1<<64)-1

def harness(task,kind):
    main=(ROOT/'Main.in').read_text()
    update='if k != 2 || i%23 == 0 then prev := v else prev := (prev &&& 0xe0000000) ||| (v &&& 0x1fffffff)'
    if task=='runs':update='if i == 0 || (if k == 0 then i%61 == 0 else if k == 1 then v%4 == 0 else if k == 2 then true else i%5 == 0) then prev := v'
    result={'compact':'r.1.foldl mix (mix r.1.size.toUInt64 r.2)',
            'partition':'r.2.foldl mix (r.1.foldl mix (mix r.1.size.toUInt64 r.2.size.toUInt32))',
            'runs':'r.foldl (fun z p => mix (mix z p.1) p.2.toUInt32) r.size.toUInt64'}[task]
    n,s=LENGTHS[kind]
    return main.replace('LONG',str(n)).replace('SHORT',str(s)).replace('UPDATE',update).replace('RESULT',result).replace('CALL','target xs' if task=='runs' else 'target t xs')

def lengths(kind,seed):
    for j in range(2 if seed==0 else 8):
        c=(j+seed)%8
        for i in range(72 if not seed else 64 if c>=6 else 2+c%2):
            z=seed+i
            yield c,z,z%18 if not seed else LENGTHS[kind][1]+z%7 if c>=6 else LENGTHS[kind][0]+z%13

def oracle(task,c,seed,n,small):
    k=c//2
    if small:
        t=[0,1,2**31,2**32-1][seed//18%4]
        xs=[[0,2**32-1,2**32-2,2**32-2,2,2,2,2**31,1][(j+seed)%9] for j in range(n)]
    else:
        t=[1<<26,1<<31,7<<29,1<<31][k]
        xs=[]
        v=seed
        for j in range(n):
            v=(1664525*v+1013904223)%2**32
            if task=='runs':
                if j==0 or [j%61==0,v%4==0,True,j%5==0][k]:x=v
            else:x=v if k!=2 or j%23==0 else (xs[-1]>>29<<29)+(v%(1<<29))
            xs.append(x)
    if task=='runs':
        runs=[(v,len(list(g))) for v,g in itertools.groupby(xs)]
        ys=list(itertools.chain.from_iterable(runs))
        z=len(runs)
    else:
        ys=[x for x in xs if x<t]
        z=len(ys)*131+1
        if task=='compact':z+=sum(ys)%2**32
        else:
            z+=n-len(ys)
            ys+=[x for x in xs if x>=t]
    for v in ys+(xs if c%2 else []):z=(z*131+v+1)&MAX
    return z

@functools.cache
def sums(task,kind):
    out={}
    for seed in [0]+SEEDS[kind]:
        totals=[0]*(8 if seed else 2)
        for c,s,n in lengths(kind,seed):
            totals[c]=(totals[c]*1009+oracle(task,c,s,n,not seed))&MAX
        out[str(seed)]=totals
    return out

def source(t,name='Baseline'):return (ROOT/t/(name+'.lean')).read_text()

def check_output(p,expected):
    v=sorted(tuple(map(int,l.split())) for l in p.stdout.splitlines())
    assert [(i,z) for i,z,t in v]==list(enumerate(expected)),(v,expected)
    return [r[-1] for r in v]
