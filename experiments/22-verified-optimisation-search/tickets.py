"""Materialise independent study packets and disjoint workloads."""
import shutil
import random
from functools import lru_cache
from common import *
from controls import checker
from library import family
import oracle

STUDY = ROOT/'study'
RESULTS = DATA/'trials'
TRAIN = [330010 + 971*i for i in range(6)]
RESERVE = [594820 + 977*i for i in range(11)]
STEPS = [30,60,120,180,300]
LENGTHS = {'train':(16381,123,768), 'reserve':(40957,381,1280)}
FIXED = ['gather-full','gather-half','gather-estimate','fused-empty','fused-full','fused-rounded']


def harness(task, kind):
    long, short, count = LENGTHS[kind]
    src=(ROOT/task/'Main.lean').read_text()
    classes=10 if task=='compact' else 4
    small=2 if task=='compact' else 1
    old=f'for k in [:if small then {small} else {classes}] do'
    new=f'for j in [:if small then {small} else {classes}] do\n    let k := if small then j else (j+seed)%{classes}'
    assert old in src
    return (src.replace(old,new).replace('32765 +',f'{long} +')
            .replace('251 +',f'{short} +').replace('input seed 1024 k',f'input seed {count} k'))


@lru_cache(None)
def sums(task,kind):
    # Run the independent Python oracle at the corresponding sizes.
    long, short, count = LENGTHS[kind]
    src=(ROOT/'oracle.py').read_text().replace('32765+',f'{long}+').replace('251+',f'{short}+')
    src=src.replace('else 1024)',f'else {count})')
    ns={}
    exec(compile(src,'oracle.py','exec'),ns)
    return {str(s):ns['expected'](task,s,s==0) for s in [0]+(TRAIN if kind=='train' else RESERVE)}


def fixed():
    pieces=['import Spec']
    for i,name in enumerate(FIXED,1):
        src=dict(family())[name]
        expr=src.split('def capacity (t : UInt32) (xs : Words) : Nat := ')[1].splitlines()[0]
        fn=src.split('def target : Kernel := fun t xs => ')[1].split()[0]
        body=src.split('def '+fn+' (t : UInt32) (xs : Words) (capacity : Nat) : Result :=\n')[1].split('\n\n')[0]
        pieces.append(f'def f{i} : Kernel := fun t xs =>\n  let capacity : Nat := {expr}\n'+body)
    return '\n\n'.join(pieces)+'\n'


def proof_check(n):
    refs='\n'.join(f'example : Goal f{i} := p{i}' for i in range(1,n+1))
    return ((PREVIOUS/'Check.in').read_text().replace('EXAMPLES',refs)
            .replace('ROOTS',','.join(f'`p{i}' for i in range(1,n+1))))


def packet(d,job):
    task,arm=job['task'],job['arm']
    match=task=='match'
    prepare(d,'compact' if match else task)
    shutil.copyfile(STUDY/'submit.py',d/'submit.py')
    shutil.copyfile(ROOT.parents[1]/'lean-toolchain',d/'lean-toolchain')
    if match:
        (d/'Fixed.lean').write_text(fixed())
        run(d,['lean','-j1','-o','Fixed.olean','Fixed.lean'])
        for n in range(1,7):
            (d/f'Check{n}.lean').write_text(proof_check(n))
        msg=(STUDY/'match.txt').read_text()
        msg+=('Prove each separately. Do not use a shared induction theorem or parameterised correctness result. You may repeat and adapt individual proof scripts.'
              if arm=='I' else 'Design and verify a shared proof covering the variants. Instantiate it as each new obligation is reached. You may build more than one generic lemma.')
    else:
        (d/'Check0.lean').write_text(checker())
        (d/'Main.lean').write_text(harness(task,'train'))
        (d/'Start.lean').write_text(baseline(task).split('theorem answer')[0] if task=='compact'
                                    else (STUDY/'Start.lean').read_text())
        msg=(STUDY/'search.txt').read_text()
        msg+=('Stable compaction below a runtime threshold and wrapping UInt32 sum. Return both. Unique and retained input arrays, sparse, half, clustered, dense and short.\n'
              if task=='compact' else 'FIFO reject on full. All capacities and traces, including zero. All replies and final contents are observable. High occupancy, alternating, sparse and bursty.\n')
        msg+=json.loads((STUDY/'arms.json').read_text())[arm]
    config=dict(task=task,arm=arm,limit=job['limit'],seeds=[] if match else TRAIN,
                sums={} if match else sums(task,'train'))
    return msg,config


def schedule():
    rng=random.Random(2281)
    waves=[]
    for i in range(1,4):
        pairs=[(t,a) for t in TASKS for a in 'ABCD']
        rng.shuffle(pairs)
        waves.append([dict(id=str(i)+a+t,task=t,arm=a,cpu=j,limit=300)
                      for j,(t,a) in enumerate(pairs)])
    matched=[(i,a) for i in range(1,4) for a in 'IS']
    rng.shuffle(matched)
    waves.append([dict(id=str(i)+a+'match',task='match',arm=a,cpu=j,limit=180)
                  for j,(i,a) in enumerate(matched)])
    return waves
