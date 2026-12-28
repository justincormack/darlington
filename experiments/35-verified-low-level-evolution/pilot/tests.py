"""Independent integer oracle, caller boundary and mutation controls."""
from prove import verify
from pathlib import Path
import random,struct,subprocess as sp,hashlib,time,json,tempfile,collections

def vectors():
    rng=random.Random(3535505)
    for na in [0,1,2,3,4,2**64-1]:
        for nb in [0,1,2,3,4,2**64-1]:
            for cap in [0,1,2,3,4,5,2**64-1]:
                for i in range(19):
                    def operand(length):
                        bits=min(length,3)*64
                        if i==0: return 0
                        if i==1: return 2**bits-1
                        if i==2: return int(bits!=0)
                        return rng.getrandbits(bits)
                    a,b=operand(na),operand(nb)
                    if i==3: a,b=2**(min(na,3)*64)-1,int(nb!=0)
                    if i==4: a,b=0,int(nb!=0)
                    x=struct.pack('<3Q',na,nb,cap)+a.to_bytes(24,'little')+b.to_bytes(24,'little')
                    prior=rng.randbytes(32)
                    n=((a+b).bit_length()+63)//64
                    rc=255 if na>3 or nb>3 or cap>4 else 254 if n>cap else n
                    new=prior if rc>=254 else (a+b).to_bytes(n*8,'little')+prior[n*8:]
                    yield x+prior,struct.pack('<Q',rc)+x+new

def native():
    cases=list(vectors())
    raw=b''.join(k for k,v in cases)
    want=b''.join(v for k,v in cases)
    for f in files:
        got=sp.check_output(['./'+f],input=raw)
        assert got==want,f
        guarded=f.replace('-','-guard-')
        assert sp.check_output(['./'+guarded],input=raw)==b''.join(v*2 for _,v in cases)
    return dict(n=len(cases),seed=3535505,
                statuses=dict(collections.Counter(v[0] for k,v in cases)),
                digest=hashlib.sha256(raw+want).hexdigest())

def mutants():
    # Text is mapped with a constant bias on this pinned non-PIE link.
    original=Path('asm-base').read_bytes()
    output={}
    with tempfile.TemporaryDirectory() as d:
        for name,(off,old,new) in dict(
           carry=(0x1243,'48134738','48034738'),
           short=(0x1265,'b804000000','b803000000'),
           store=(0x11fd,'48894f48','48894f50'),
           clobber=(0x11fa,'488b0e48894f48','488b1e48895f48'),
           target=(0x11eb,'e875000000','e844000000'),
           status=(0x11c6,'b8ff000000','b8fd000000')).items():
            orig,edit=bytes.fromhex(old),bytes.fromhex(new)
            assert original[off:off+len(orig)]==orig and len(orig)==len(edit)
            file=Path(d)/name
            blob=original[:off]+edit+original[off+len(edit):]
            file.write_bytes(blob)
            try:
                verify(str(file))
            except AssertionError as e:
                output[name]=dict(hash=hashlib.sha256(blob).hexdigest(),failure=str(e))
            else:
                raise RuntimeError('false acceptance '+name)
    return output

files=['asm-base','asm-edited','rust-base','rust-edited']
if __name__=='__main__':
    t=time.monotonic()
    checks={'native':native(),'mutants':mutants()}
    checks.update(wall=time.monotonic()-t)
    print(json.dumps(checks,indent=2))
