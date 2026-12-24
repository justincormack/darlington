"""Borrowed grid, using 10's source builder and independent fixtures."""
from common12 import *
import sys
import random
from functools import cache
AFF=os.sched_getaffinity(0)
TEN=HERE.parent/'10-rust-compiler-optimisations'
sys.path.insert(0,str(TEN))
import matrix
from matrix import bench,packets,expected
import signs
sys.path.insert(0,str(HERE))
os.sched_setaffinity(0,AFF)
TRAIN=[(769,19,2,1),(4095,4,0,0)]
DEV=[(2305,4,8,0),(4095,16,8,0)]
FRESH=[(1237,13,2,1),(3583,7,5,0),(5633,3,1,1)]
MIX={'primary':[6,1,2,1],'contrast':[1,1,2,6]}
KEY='caller width stride mode q left split'
PROF={'B':'primary','X':'contrast','D':'primary'}


def cases(shapes):
    for w,s,q,x in shapes:
        for c in ('early','required','audit'):
            for mode,stride in [('scan',1),('scan',s),('distinct',s),('mixed',s)]:
                yield (c,w,stride,mode,q,x,'even')


def category(k):
    return (0 if int(k[2])==1 else 1) if k[3]=='scan' else (2 if k[3]=='distinct' else 3)


@cache
def payload(k):
    c,w,s,m,q,x,split=k
    return packets(w,s,m,split),expected(k)


def argv(exe,k,reps):
    c,w,s,m,q,x,_=k
    return [str(exe),'borrowed','direct',c,str(w),str(q),str(x),str(reps)]


def request(exe,k,reps):
    wire,digest=payload(k)
    res=sp.run(argv(exe,k,reps),input=wire,capture_output=True,check=True)
    ns=list(map(int,res.stdout.split()))
    assert len(ns)==8 and ns[-1]==digest*reps%(1<<64)
    return ns


def training(mix):
    return [k for k in cases(TRAIN) for _ in range(MIX[mix][category(k)])]


def train(label,mix,exe):
    rows=[]
    for k in training(mix):
        vals=request(exe,k,61)
        rows.append([*k,64,len(payload(k)[0].splitlines()),sum(len(b)//2 for b in payload(k)[0].splitlines()),vals[-1]])
    save('train-'+label,KEY+' streams packets bytes digest',rows)
    return len(rows)*64


def trace(exe):
    bench.RUST=exe
    n=0
    for line in bench.CORPUS.read_text().splitlines():
        c=json.loads(line)
        for src in ('direct','checkpoint'):
            y,_=bench.rust('borrowed',src,c['caller'],c['w'],c['q'],c['left'],
                           ('\n'.join(c['wire'])+'\n').encode(),'test')
            assert y==c['expected']
            n+=1
    return n


def folder(label):
    return WORK/('grid-'+label)


def source(v):
    d=WORK/('source-'+v)
    reset(d)
    if v=='hint':
        from grid_checks import change
        matrix.source(d,'base')
        change(d,v)
    else:
        matrix.source(d,v)
    return d


def report(label,exe):
    (exe.parent/'asm').write_text(run(['objdump','-Cd','--no-show-raw-insn',exe]))
    return dict(**metrics(exe),traces=trace(exe))


def build(label,v,parent=None,extra=()):
    d=folder(label)
    reset(d)
    src=source(v) if not parent else WORK/('source-'+v)
    files=sorted((src/'src').glob('*.rs'))
    digest=hashlib.sha256(b''.join(p.name.encode()+p.read_bytes() for p in files)).hexdigest()
    rec=dict(variant=v,source=digest)
    flags=''
    def compile(out,flags):
        return cargo(src,out,'activity-grid',flags,extra)
    if label in PROF:
        rec['training']=profile(d,compile,lambda exe:train(label,PROF[label],exe))
        rec['mix']=PROF[label]
        flags='-Cprofile-use='+str(d/'merged.profdata')
    elif parent:
        flags=load('grid-'+parent)['build']['flags'].replace('$W',str(WORK))
        rec['parent']=parent
    rec['build']=compile(d/'grid',flags)
    rec.update(report(label,d/'grid'))
    if not parent:
        before=list((d/'raw').glob('*.profraw'))
        rec['inspection']=compile(d/'inspect',(flags+' --emit=llvm-ir,mir').strip())
        deps=src/'target12'/TARGET/'release/deps'
        ir=b'\n'.join(p.read_bytes() for p in sorted(deps.glob('*.ll')))
        assert b'activity_grid' in ir
        (d/'app.ll').write_bytes(ir)
        rec['ir']=sha(d/'app.ll')
        assert before==list((d/'raw').glob('*.profraw'))
    record('grid-'+label,rec)
    print(label,v,rec['text'],rec['build']['warnings'],flush=True)


def sample(tag,labels,jobs):
    bins={a:folder(a)/'grid' for a in labels}
    for a,e in bins.items():
        assert sha(e)==load('grid-'+a)['binary']
    for k in jobs:
        payload(k)
    rows=[]
    rng=random.Random(1201)
    initial=start()
    for r in range(14):
        rng.shuffle(jobs)
        for k in jobs:
            rng.shuffle(labels)
            n=12 if k[1]<1500 else 4
            for a in labels:
                vals=request(bins[a],k,n)
                rows.append([*k,a,r,n,*vals])
    finish(tag,initial)
    save(tag,KEY+' arm round reps '+' '.join(bench.SCOPES)+' digest',rows)


if __name__=='__main__':
    if sys.argv[1]=='pilot':
        for label in ['A','B','X']:
            build(label,'base')
        sample('pilot',['A','B','X'],list(cases(TRAIN)))
