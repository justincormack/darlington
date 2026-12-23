"""Shared packets, independently supplied logical IDs and full expected traces."""
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'05-activity-grid'
sys.path.insert(0,str(OLD))
import verify
import run

P = run.ROOT/'.lake/rust06'
DATA = HERE/'data'
CORPUS = HERE/'cases.jsonl'


def examples():
    for w,s,mode in [(1,0,'scan'),(3,1,'scan'),(7,2,'scan'),(16,255,'scan'),
                     (5,1,'mixed'),(9,0,'mixed'),(17,8,'distinct')]:
        wire = verify.packets(w,s,mode)
        base = list(range(0,w,s)) if s else []
        base = [row*w+c for row in range(8) for c in base]
        logical = [base]*6
        if mode=='mixed':
            dup = [2]+base+[2]
            logical = [base,dup,base,dup,[],dup+[8*w]]
        yield w,wire,logical
    rng = random.Random(605)
    for w in [1,2,3,4,5,7,9,11,17,33]:
        n = 8*w
        logical = [[0,1,w-1,w,n-1,1],[],[3,3,0xffffffff],[n],[],[1,1]]
        logical[1] = [rng.randrange(n) for _ in range(w*2)]
        logical[4] = [rng.randrange(n) for _ in range(w+5)]
        fragments = []
        for t,ids in enumerate(logical):
            cut = rng.randrange(len(ids)+1)
            for half in [ids[:cut],ids[cut:]]:
                fragments.append(bytes([t])+b''.join(i.to_bytes(4,'little') for i in half))
        # Shuffle interleavings while keeping each interval's two parts in order.
        order = list(range(6))*2
        rng.shuffle(order)
        pending = [fragments[i:i+2] for i in range(0,12,2)]
        yield w,[pending[t].pop(0) for t in order],logical


def cases():
    for j,(w,wire,logical) in enumerate(examples()):
        q,left = [0,1,8][j%3],j%2
        caller = ['audit','required','early'][j%3]
        # Include audited cases with rectangles too.
        if j%4==2:
            caller = 'audit'
        audit = caller=='audit'
        expected = verify.trace(w,wire,q,left,audit)
        yield dict(w=w,q=q,left=left,caller=caller,wire=[x.hex() for x in wire],
                   expected=expected), dict(w=w,q=q,left=left,audit=audit,
                                            packets=list(map(list,wire)),ids=logical)


def check_lean(pairs):
    p = P/'oracle'
    p.mkdir(parents=True,exist_ok=True)
    shutil.copytree(OLD.parent/'02-property-driven-updates/Sparse',p/'Sparse',dirs_exist_ok=True)
    shutil.copy(OLD.parent/'03-static-selection/Range.lean',p/'Sparse')
    for f in ['Grid.lean','Reports.lean']:
        shutil.copy(OLD/f,p)
    (p/'lakefile.toml').write_text('name = "oracle"\n'+''.join(
        f'[[lean_lib]]\nname = "{m}"\n' for m in ['Sparse','Grid','Reports']))
    src = (OLD/'Main.lean.in').read_text()
    ref = src[src.index('structure Config'):src.index('@[noinline] def packed')]
    ref += src[src.index('structure Expected'):src.index('structure Sample')]
    ref = ref.replace('(stride : Nat) (mode : String)','(ids : Array (List Nat))')
    ref = ref.replace('logical c.w c.rows stride mode t','ids[t]!')
    (p/'Check.lean').write_text((HERE/'Check.lean.in').read_text().replace('REFERENCE',ref))
    (p/'input').write_text(''.join(json.dumps(c)+'\n' for _,c in pairs))
    subprocess.run(['lake','build','Reports'],check=True,cwd=p)
    result = subprocess.run(['lake','env','lean','--run','Check.lean','input'],
                            cwd=p,stdout=subprocess.PIPE,text=True)
    if result.returncode:
        raise RuntimeError(result.stdout[-1000:])
    lines = [json.loads(s.replace('#[','[')) for s in result.stdout.splitlines()]
    assert len(lines)==8*len(pairs)
    for i,(case,_) in enumerate(pairs):
        chunk = lines[i*8:i*8+8]
        assert [chunk[:6],*chunk[6:]]==case['expected'],i


def main():
    pairs = list(cases())
    check_lean(pairs)
    text = ''.join(json.dumps(c,separators=(',',':'))+'\n' for c,_ in pairs)
    if '--write' in sys.argv:
        CORPUS.write_text(text)
    assert CORPUS.read_text()==text
    good = verify.packets(3,1,'distinct')
    for bad in [[],good[:-1],[b'']*6,[b'\x00\x01',*good[1:]],
                [b'\x06',*good[1:]],[b'\x01',*good[1:]]]:
        try:
            verify.decode(3,bad)
        except ValueError:
            continue
        raise AssertionError('malformed framing accepted')
    print(len(pairs),'Lean and Python traces agree, six framing errors rejected')


if __name__=='__main__':
    main()
