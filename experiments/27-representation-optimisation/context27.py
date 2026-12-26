from bench27 import *
import itertools,random,shutil,tempfile,concurrent.futures as cf
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
WORK=ROOT.parents[1]/'.lake/e27'
os.environ['W']=str(WORK)
sys.path.append(str(ROOT.parent/'23-property-discovery'))
from session import write,read,session,table
import check27
os.sched_setaffinity(0,{4,5,6,7})
def prep(d,task,arm,seed=13,src=None):
    d.mkdir(exist_ok=True,parents=True)
    ext=EXT[arm]
    if src==None:src=(ROOT/task/('matched.s' if ext=='s' else 'start.'+ext)).read_text()
    (d/('kernel.'+ext)).write_text(src)
    (d/'job.json').write_text(json.dumps([task,arm,seed]))
    for f in ['abi.s','driver.c','bench27.py']:
        shutil.copy(ROOT/f,d)
    if arm in 'ST':
        for f in ['interface.json','roles.md']:shutil.copy(ROOT/task/f,d)
    if arm=='T':shutil.copy(ROOT/'check27.py',d)
    run(d,'cc','-O3','-march=x86-64-v3','-D'+task.upper(),'-c','driver.c','-o','driver.o')
    run(d,'cc','-c','abi.s','-o','abi.o')
def sibling(cpu):
    vals=list(map(int,Path('/proc/stat').read_text().splitlines()[cpu+9].split()[1:9]))
    return sum(vals)-sum(vals[3:5])
def order(body):
    rows=[]
    for l in body.splitlines():
        if re.match(r'\s*[a-f0-9]+:',l):
            ins=' '.join(l.split()[1:])
            ins=re.sub(r'\b[0-9a-f]+ <[^>]*?(\+0x[a-f0-9]+)?>',r'<\1>',ins)
            ins=re.sub(r'\[rip[+-]0x[a-f0-9]+\]','[rip]',ins)
            rows.append(ins)
    return rows
def graph(d):
    dump=run(d,'objdump','-d','--no-show-raw-insn','-Mintel','kernel.o')
    data=run(d,'objdump','-s','kernel.o')
    return dict(obj=sha((d/'kernel.o').read_bytes()),shape=sha(repr(order(dump)).encode()),code=dump,
                sections=data,entry=next(l for l in run(d,'nm','program').splitlines() if l.endswith(' T work')))
