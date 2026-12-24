"""Track the code and allocated ELF sections separately from full executable identity."""
from measure import *
import struct
def sections(path):
    b=path.read_bytes()
    assert b[:6]==b'\x7fELF\x02\x01'
    off=struct.unpack_from('<Q',b,40)[0]
    size,count,names=struct.unpack_from('<3H',b,58)
    assert size==64
    sh=[struct.unpack_from('<IIQQQQIIQQ',b,off+i*size) for i in range(count)]
    namebase=sh[names][4]
    data={}
    for start,kind,flags,addr,pos,n,_,_,align,_ in sh[1:]:
        name=b[namebase+start:b.index(0,namebase+start)].decode()
        assert name not in data
        data[name]=[flags,addr,n,align,digest(b[pos:pos+n] if kind!=8 else b'')]
    return data
def compare(i):
    a,b=[sections(binary(i,k)) for k in 'BC']
    assert a.keys()==b.keys()
    diff=sorted(k for k in a if a[k]!=b[k])
    def allocated(s):
        return digest(json.dumps({k:v for k,v in s.items() if v[0]&2 and k!='.note.gnu.build-id'},sort_keys=True).encode())
    return dict(step=i,B=sha(binary(i,'B')),C=sha(binary(i,'C')),textB=a['.text'][-1],textC=b['.text'][-1],
                loadedB=allocated(a),loadedC=allocated(b),changed=diff)
if __name__=='__main__':dump(D/'sections.json',[compare(i) for i in range(31)])
