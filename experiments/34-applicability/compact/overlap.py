"""Test within one allocation when the caller needs only the output prefix."""
import ctypes as c
from pathlib import Path
U = c.c_uint64
class Pair(c.Structure):
    _fields_ = [('count',U), ('sum',U)]
for name in ['liba.so','liba2.so']:
    lib = c.CDLL(str(Path(name).resolve()))
    for k in ('strict','packed'):
        f = getattr(lib,k)
        f.restype = Pair
        f.argtypes = [c.POINTER(U),U,c.POINTER(U)]
        for offset in (-2, 0, 16):
            buf = (U*50)()
            def view(i):
                return c.cast(c.byref(buf,8*i),c.POINTER(U))
            x = list(range(0,32,2))+list(range(1,33,2))
            want = x[16:]
            buf[2:34] = x
            out = 2+offset
            r = f(view(2),32,view(out))
            ok = r.count == 16 and r.sum == sum(want) and buf[out:out+16] == want
            print(name,k,offset,r.count,r.sum,ok)
            assert ok == (offset != 16 or k=='strict')
