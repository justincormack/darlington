from grid12 import *
from postlink import bolt

PADS=[4,20,36,52]
RELOC=['-C','link-arg=-Wl,--emit-relocs']


def post(a):
    build(a+'r','base',a,RELOC)
    d=folder(a+'b')
    reset(d)
    rec=bolt(folder(a+'r')/'grid',d/'grid',['python3','grid_layout.py','train',a+'r'])
    rec.update(report(a+'b',d/'grid'))
    record('grid-'+a+'b',rec)


if __name__=='__main__':
    if sys.argv[1]=='train':
        for k in training('primary'):
            request(folder(sys.argv[2])/'grid',k,61)
    elif sys.argv[1]=='bolt':
        for a in sys.argv[2:]:
            post(a)
    elif sys.argv[1]=='pads':
        for a in sys.argv[2:]:
            for n in PADS:
                build(a+str(n),load('grid-'+a)['variant'],a,['-C','link-arg=-Wl,--build-id=0x'+'10'*n])
