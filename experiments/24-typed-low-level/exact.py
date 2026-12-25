"""Produce the complete expected byte stream independently of native timing checksums."""
from tasks24 import *
from array import array

def expected_bytes(t,seed):
    out=array('I')
    assert sys.byteorder=='little' and out.itemsize==4
    for c,z,n in cases('reserve',seed):
        k=c//2
        rng=z
        xs=[]
        for i in range(n):
            rng=(rng*1664525+1013904223)&0xffffffff
            if not seed:
                x=[0,4294967295,1,1,0,0,0,2147483648,2147483647][(i+z)%9]
            elif t=='compact':
                x=rng
                if k==3 and i%47:
                    x=(xs[-1]&0x80000000)|(rng&0x7fffffff)
            else:
                change=[i>=n-13 or i%109==0,i<13 or i%109==13,True,
                        rng<9*2**26,i%3==0,False,i%51==0,i>=20][k]
                x=rng if i==0 or change else xs[-1]
            xs.append(x)
        if t=='compact':
            limit=[67108864,2147483648,4026531840,2147483648,2147483648,4294967295,0,1073741824][k]
            ys=list(filter(lambda x:x<limit,xs))
            out.extend([len(ys),*ys,sum(ys)&0xffffffff,c%2])
            if c%2:out.extend([n,*xs])
        else:
            cap=[257,10000,7,39,5,1,17,4096][k] if seed else [1,2,7,16,32,33,65,128][z%8]
            ys=[]
            for x in xs:
                if ys and x==ys[-2] and ys[-1]<cap:ys[-1]+=1
                else:ys.extend([x,1])
            out.extend([len(ys)//2,*ys])
    return out.tobytes()

RESERVE=[0,*SEEDS['reserve']]
@functools.cache
def exact(t,seed):
    return expected_bytes(t,seed)
