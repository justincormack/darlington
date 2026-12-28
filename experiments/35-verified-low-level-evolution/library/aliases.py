"""Independent direct tests for add_into in a second link of the same object."""
import ctypes as c
from pathlib import Path
import random
import subprocess
import sys

def run(d,seed):
    so=d/'worker.so'
    subprocess.run(['gcc','-shared','-o',so,d/'worker.o'],check=True)
    f=c.CDLL(str(so.resolve())).add_into
    f.argtypes=[c.c_void_p,c.c_void_p,c.c_uint64]
    f.restype=c.c_uint64
    rng=random.Random(seed)
    mask=(1<<64)-1
    edge=[0,1,2,mask,mask+1,mask+2,1<<127,(1<<128)-1]
    pairs=[(a,b) for a in edge for b in edge]
    pairs += [(rng.getrandbits(k),rng.getrandbits(k)) for k in (63,64,128) for _ in range(1024)]
    count=0
    for a,b in pairs:
        y=(a+b)%(1<<128)
        n=(y.bit_length()+63)//64
        for cap in [0,1,2,3,mask]:
            status=255 if cap>2 else 254 if n>cap else n
            for offset in (1,6):
                expect=[7,a&mask,a>>64,b&mask,b>>64,9,~y&mask,~(y>>64)&mask,11]
                mem=(c.c_uint64*9)(*expect)
                if status<=2:
                    expect[offset:offset+n]=[y&mask,y>>64][:n]
                actual=f(c.byref(mem,8),c.byref(mem,offset*8),cap)
                if status!=actual or list(mem)!=expect:
                    raise ValueError((a,b,cap,offset,status,actual,expect,list(mem)))
                count+=1
    print(d,seed,count,'passed')

if __name__=='__main__':
    run(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 35245)
