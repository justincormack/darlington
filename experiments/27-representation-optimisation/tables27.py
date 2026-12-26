"""Check 16 physical AVX2 mask rows against the pure model, where recognised."""
from analyse27 import *
import struct

def panel(binary,address,length):
    assert binary[:6]==b'\x7fELF\x02\x01'
    phoff=struct.unpack_from('<Q',binary,32)[0]
    size,count=struct.unpack_from('<HH',binary,54)
    for i in range(count):
        kind,flags,off,base,_,n=struct.unpack_from('<IIQQQQ',binary,phoff+size*i)
        if kind==1 and base<=address and address+length<=base+n:
            return binary[off+address-base:off+address-base+length]
def holds(data,width):
    if not data or len(data)!=128*width:return False
    for mask in range(16):
        row=[data[(8*mask+i)*width]&7 for i in range(8)]
        want=[i for i in range(8) if mask&(1<<(i//2))]
        if row[:len(want)]!=want:return False
    return True

def recognise(program,linked):
    for addr in set(re.findall(r'lea .*?\[rip.*?\] # ([0-9a-f]+)',linked)):
        for width in (1,4):
            data=panel(program,int(addr,16),128*width)
            if holds(data,width):
                bad=bytearray(data)
                bad[8*width]^=1
                assert not holds(bad,width)
                return dict(address=addr,width=width,table=data.hex())

def tables():
    rows=[]
    for id,r in reserve_data().items():
        if r['task']!='compact' or 'failure' in r:continue
        for pad,g in r['placements'].items():
            if not set(g['ops']) & {'vpermd','vpermps'}:continue
            binary=(WORK/'bench'/id/pad/'program').read_bytes()
            assert sha(binary)==g['bin']
            x=recognise(binary,g['linked'])
            rows.append(dict(id=id,pad=pad,bin=g['bin'],address=None,width=None,table=None)| (x or {}))
    table(DATA/'tables.csv',rows)
if __name__=='__main__':tables()
