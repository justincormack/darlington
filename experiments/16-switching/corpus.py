"""Immutable ASCII text trees. Each record is 128 bytes including the LF."""
import hashlib,json,random,os
from pathlib import Path
D=Path(__file__).resolve().parent/'data'
W=Path(os.environ.setdefault('W',str(D.parents[2]/'.lake/rust16'))).resolve()

def digest(buf):return hashlib.sha256(buf).hexdigest()
def sha(p):return digest(p.read_bytes())
def dump(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(x,indent=1,sort_keys=True)+'\n')
def load(p):return json.loads(p.read_bytes())

def tree(group,kind,count,lines,seed):
    root=W/group/kind/'src'
    root.mkdir(exist_ok=True,parents=True)
    rng=random.Random(seed)
    checks={}
    expected=[]
    for i in range(count):
        n=lines+rng.randrange(lines//2+1)
        pad=(f'record {rng.getrandbits(64):016x} '.encode()+b'text value '*10)[:127]+b'\n'
        data=bytearray(pad*n)
        occurs=range(rng.randrange(24),n,4001)
        for k in occurs:data[k*128:k*128+6]=b'MARKER'
        name=f'f{i:04}.txt'
        path=root/name
        path.write_bytes(data)
        checks[name]=digest(data)
        if occurs:expected.append(f'src/{name}:{len(occurs)}\n')
    assert set(checks)=={p.name for p in root.iterdir()}
    return dict(n=count,seed=seed,lines=lines,bytes=sum(p.stat().st_size for p in root.iterdir()),
                output=digest(''.join(expected).encode()),hash=digest(json.dumps(checks,sort_keys=True).encode()))
def verify():
    for k,item in load(D/'inputs.json').items():
        root=W/k/'src'
        checks={p.name:sha(p) for p in root.iterdir()}
        assert digest(json.dumps(checks,sort_keys=True).encode())==item['hash']
if __name__=='__main__':
    trees={}
    for i,(g,small,large) in enumerate([('train',(1400,8),(6,65536)),('hold1',(1720,11),(9,53000)),('hold2',(1980,6),(4,135000))]):
        for k,args in zip(['small','large'],[small,large]):
            trees[g+'/'+k]=tree(g,k,*args,16001+2*i+(k=='large'))
    dump(D/'inputs.json',trees)
