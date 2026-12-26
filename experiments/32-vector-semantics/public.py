"""Pilot controls and constants for the nominated public loops."""
from verify import *
maps={
'R1':dict(k=16,regs={'rax':'i','rdi':'x','r8':'m-m%16','rcx':'m','rdx':'m%16','rsi':'x+8*(m-m%16)'},const={'ymm1':'zero','ymm2':'mask','ymm3':'lut'},acc=['ymm'+str(j) for j in range(4,8)],carry=['ymm0',3]),
'R3':dict(k=32,regs={'rax':'x+8*i+136','r10':'8*((m-i)//32)','rdi':'x','rcx':'m%4','rdx':'m//4','r9':'8*(m//32)','r8':'(m//4)%8','rsi':'x+256*(m//32)'},const={'ymm1':'mask','ymm2':'lut'},acc=['ymm4','ymm5'],carry=['ymm3',3])}
def test():
    for k,h in maps.items():
        a,b=cli.read(D/'regions.json')[k][:2]
        for p in (0,32):
            t=time.perf_counter()
            v=verify(path(k,p),a,b,True,h)
            verify(path(k,p),a,b,True,{**h,**v},True)
            print(k,p,len(v['steps']),v['terms'],time.perf_counter()-t)
if __name__=='__main__':test()
