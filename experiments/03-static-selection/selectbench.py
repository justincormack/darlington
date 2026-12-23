"""Generate a separate production caller and executable for each choice."""
from collections import defaultdict
import csv
from pathlib import Path
import random
import re
import shutil
import sys
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent/'02-property-driven-updates'
sys.path.insert(0, str(OLD))
from bench import output, machine
from verify import initial, delta, MASK
from analyse import interval

WORK = ROOT/'.lake/selection'
DATA = HERE/'data'
CONFIG = '''name = "selection"
defaultTargets = ["trial"]
[[lean_lib]]
name = "Sparse"
[[lean_lib]]
name = "Static"
[[lean_lib]]
name = "Policy"
[[lean_exe]]
name = "trial"
root = "Main"
'''


def save(file,head,rows):
    with (DATA/file).open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(head.split())
        out.writerows(rows)


def init(p):
    p.mkdir(parents=True,exist_ok=True)
    shutil.copytree(OLD/'Sparse',p/'Sparse',dirs_exist_ok=True)
    for name in ['Main.lean','Static.lean']:
        shutil.copy(HERE/name,p)
    (p/'lakefile.toml').write_text(CONFIG)


def policy(path, caller='early'):
    call = {'reference':'snapshot xs is', 'direct':'current xs is',
            'static':'proven xs is (stride_valid xs.size)',
            'mode':'applyUpdate 1 xs is', 'checked':'(checked xs is).get!'}[path]
    return body('stride16 xs.size',call,caller)


def body(producer,call,caller):
    before = 'let a := digest xs' if caller=='early' else ''
    after = {'early':'return (t1-t0, t3-t2, a, digest result)',
             'retain':'return (t1-t0, t3-t2, digest xs, digest result)',
             'required':'return (t1-t0, t3-t2, consumePair (xs, result))'}[caller]
    return f'''import Static
import Sparse.Caller
open Sparse

@[noinline] def runCase (n step : Nat) (seed : UInt64) : IO (Nat × Nat × UInt64 × UInt64) := do
  let xs := prepare n seed
  let t0 ← IO.monoNanosNow
  let is := {producer}
  let t1 ← IO.monoNanosNow
  {before}
  let t2 ← IO.monoNanosNow
  let result := {call}
  let t3 ← IO.monoNanosNow
  {after}
'''


def compile_case(p, name, src):
    dest = p/name
    dest.mkdir(exist_ok=True)
    (p/'Policy.lean').write_text(src)
    (dest/'Policy.lean').write_text(src)
    (dest/'lake.log').write_text(output('lake','-v','build',cwd=p))
    b = p/'.lake/build'
    shutil.copy(b/'ir/Policy.c',dest)
    shutil.copy(b/'bin/trial',dest)
    trace = output('lake','env','lean','-Dtrace.compiler.ir.result=true','Policy.lean',cwd=p)
    assert 'runCase' in trace
    (dest/'ir.txt').write_text(trace)
    asm = output('objdump','-dr',b/'ir/Policy.c.o.export')
    (dest/'asm').write_text(asm)
    syms = output('nm',dest/'trial')
    fn = next(line.split()[-1] for line in syms.splitlines() if line.endswith(('_runCase','_runCase___redArg')))
    (dest/'linked').write_text(output('objdump','--disassemble='+fn,dest/'trial'))
    return [name,*[int(bool(re.search(' '+s+'$',syms,re.M))) for s in
                   ['sparse_current','sparse_snapshot','sparse_classify','sparse_checked','lp_selection_Sparse_writeFrom','lp_selection_Sparse_applyUpdate']],
            (dest/'trial').stat().st_size]


def timings(p,names,steps,file):
    rows = []
    rng = random.Random(391)
    for r in range(14):
        jobs = [(k,n,s) for k in names for n in [4096,32768] for s in steps]
        rng.shuffle(jobs)
        for k,n,s in jobs:
            reps = max(12,262144//n)
            times = list(map(int,output(p/k/'trial',str(n),str(s),str(reps)).split()))
            count = reps+3
            old = initial(n,'random',count)
            assert times[3:]==[old,(old+count*delta(n,tuple(range(0,n,s))))&MASK],(k,times)
            rows.append([r,k,n,s,reps,*times])
    save(file,'round path n stride reps total construct kernel old new',rows)


def samples(file):
    runs = defaultdict(list)
    with (DATA/file).open() as f:
        for row in csv.DictReader(f):
            for scope in ['total','construct','kernel']:
                k = row['path'],int(row['n']),int(row['stride']),scope
                assert int(row['round'])==len(runs[k])
                runs[k].append(int(row[scope])/int(row['reps']))
    assert all(len(x)==14 for x in runs.values())
    return {k:v[5:] for k,v in runs.items()}


def summarise():
    runs = samples('static.csv')
    rows = []
    for (k,n,s,scope),v in sorted(runs.items()):
        rows.append([k,n,scope,median(v),*interval(v,runs['reference',n,s,scope]),
                     *interval(v,runs['direct',n,s,scope])])
    save('static-summary.csv','path n scope ns vs_ref lo hi effect vs_direct direct_lo direct_hi direct_effect',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        p = WORK/'list'
        init(p)
        (DATA/'machine.txt').write_text(machine().rstrip()+'\n')
        paths = ['reference','direct','static','mode','checked']
        symbols = [compile_case(p,k,policy(k)) for k in paths]
        save('symbols.csv','path current snapshot classify checked writeFrom dispatcher bytes',symbols)
        for k in ["static","direct"]:
            linked = (p/k/"linked").read_text()
            assert "<sparse_current>" in linked and "applyUpdate" not in linked
            assert not any(symbols[paths.index(k)][2:-1])
        assert symbols[3][-2] and symbols[4][3:6] == [1,1,1]
        timings(p,paths,[16],'static.csv')
    summarise()
