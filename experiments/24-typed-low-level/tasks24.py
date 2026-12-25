"""Generate caller, independent oracle and common evidence for the two changes."""
import baseline, meter
from native import *
import itertools,functools,re,shutil,sys
ROOT=baseline.ROOT
DATA=baseline.DATA
TASKS=['runs','compact']
MAX=2**64-1
SEEDS={'pilot':[32112,32115,32157,32159],'train':[91261,91731,91973,92111],'reserve':[657104+237*i for i in range(8)]}
SIZES={'pilot':(719,37),'train':(1747,87),'reserve':(4093,163)}
def text(t,name):return (ROOT/t/(name+'.lean')).read_text()

def spec(t,pilot=False):
    s=text(t,'Spec')
    if pilot and t=='compact':return s.replace('if audit then some xs else none','some xs')
    if pilot:return s.replace('chunk limit xs.toList','chunk 7 xs.toList')
    return s

def main(t,kind):
    n,s=SIZES[kind]
    a=(ROOT/'Main.in').read_text().replace('LONG',str(n)).replace('SHORT',str(s))
    is_runs=t=='runs'
    if is_runs:
        update='''let change := match k with
      | 0 => i%61 == 0
      | 1 => i < 10 || (i-9)%61 == 0
      | 2 => true
      | 3 => (v >>> 26) < 17
      | 4 => i%3 == 0
      | 5 => i == 0
      | 6 => i%34 == 0
      | _ => i == 0 || i > 10
    if i == 0 || change then prev := v'''
        if kind=='reserve':
            update=update.replace('i%61 == 0','i%109 == 0 || i >= n-13').replace('i < 10 || (i-9)%61','i < 14 || (i-13)%109').replace('i > 10','i > 19').replace('i%34','i%51').replace('< 17','< 9')
    else:
        update='''if k != 3 || i%PERIOD == 0 then prev := v else prev := (prev &&& 0x80000000) ||| (v &&& 0x7fffffff)'''.replace('PERIOD','47' if kind=='reserve' else '19')
    return (a.replace('UPDATE',update).replace('TYPEOUT','Result' if is_runs else 'Delivery')
            .replace('CALL','target limit xs' if is_runs else 'target audit t xs')
            .replace('SNAP','if audit then some xs else none' if is_runs else 'none')
            .replace('OLD','old' if is_runs else 'out.2')
            .replace('RESULT','out.foldl (fun z p => mix (mix z p.1) p.2.toUInt32) out.size.toUInt64' if is_runs else
                     'out.1.1.foldl mix (mix out.1.1.size.toUInt64 out.1.2)'))

def cases(kind,seed):
    long,short=SIZES[kind]
    for c in range(16):
        for j in range(26 if not seed else 20 if c//2==4 else 2):
            z=seed+j
            yield c,z,(j if not seed else (short if c//2==4 else long)+z%17)

def sample(task,kind,c,z,n):
    k=c//2
    res=kind=='reserve'
    limit=[1,2,7,16,32,33,65,128][z%8] if z<26 else [257,10000,7,39,5,1,17,4096][k]
    t=[1<<26,1<<31,0xf0000000,1<<31,1<<31,2**32-1,0,1<<30][k]
    xs=[]
    v=z
    for i in range(n):
        v=(1664525*v+1013904223)%2**32
        if z<26:x=[0,2**32-1,1,1,0,0,0,2**31,2**31-1][(i+z)%9]
        elif task=='compact':
            x=v if k!=3 or i%(47 if res else 19)==0 else (x>>31<<31)+v%2**31
        else:
            reset=[(i%109==0 or i>=n-13) if res else i%61==0,
                   (i<=13 or (i-13)%109==0) if res else (i<=9 or (i-9)%61==0),
                   True,(v>>26)<(9 if res else 17),i%3==0,False,i%(51 if res else 34)==0,i>(19 if res else 10)]
            if not i or reset[k]:x=v
        xs.append(x)
    if task=='runs':
        if kind=='pilot':limit=7
        ys=[]
        for x,g in itertools.groupby(xs):
            q,r=divmod(len(list(g)),limit)
            ys+=[x,limit]*q+([x,r] if r else [])
        live=len(ys)//2
        u=live
    else:
        ys=[x for x in xs if x<t]
        live=len(ys)
        u=live*131+sum(ys)%2**32+1
    saved=bool(c%2 or (kind=='pilot' and task=='compact'))
    for v in ys+[int(saved)]+(xs if saved else []):u=(u*131+v+1)&MAX
    return u,live

@functools.cache
def expected(t,kind,seed):
    sums=[0]*16
    dims=[]
    for c,z,n in cases(kind,seed):
        u,live=sample(t,kind,c,z,n)
        sums[c]=(sums[c]*1009+u)&MAX
        dims.append([n,live])
    return sums,dims

def check(p,t,kind,seed):
    a=[list(map(int,l.split())) for l in p.stdout.splitlines()]
    assert [[i,z] for i,z,_ in a]==[list(x) for x in enumerate(expected(t,kind,seed)[0])],(p.args,a)
    return [dt for _,_,dt in a]
