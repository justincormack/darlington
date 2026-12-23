"""Replay independent changes on two warm Lake projects. Never edit the source tree."""
from collections import defaultdict
import csv
import random
import re
import shutil
import shlex
import subprocess as sp
from statistics import median
import sys

from bench import BUILD, ROOT, DATA, output, instrument, BIN, CLANG
from build import timed
from verify import initial, delta, MASK
from analyse import interval, save

WORK = BUILD.parent/'changes'
PROVEN = '''open Sparse

def proven (n : Nat) (is : List Nat) (_ : Valid n is) : List Nat × UInt8 := (is, 1)

'''
BASE = PROVEN + 'def choose (n : Nat) := proven n (stride16 n) (stride_valid n)\n'
STRIDE = PROVEN + '''
def stride8 (n : Nat) := List.range' 0 ((n + 7) / 8) 8

theorem valid8 (n : Nat) : Valid n (stride8 n) := by
  refine ⟨List.nodup_range' 8 (by decide), ?_⟩
  intro j hj
  obtain ⟨i, hi, rfl⟩ := List.mem_range'.mp hj
  omega

def choose (n : Nat) := proven n (stride8 n) (valid8 n)
'''
REPEAT = '''open Sparse

def repeated (n : Nat) := if n == 0 then [] else 0 :: stride16 n

theorem not_valid : ¬ Valid 1 (repeated 1) := by
  intro h
  have bad := h.1
  simp [repeated, stride16] at bad

def choose (n : Nat) := (repeated n, (2 : UInt8))
'''
MAIN = '''open Sparse

def main : IO Unit := do
  let n := 32768
  let (is, mode) := choose n
  let (_, old, new) ← pipeline 1 mode n 42 is
  IO.println s!"{mode} {old} {new}"
'''
EDITS = ['unchanged','stride','repeat','required']


def sources(layout, edit):
    policy = {'stride':STRIDE, 'repeat':REPEAT}.get(edit,BASE)
    main = MAIN.replace('pipeline 1','pipeline 2') if edit=='required' else MAIN
    files = {f'Sparse/{m}.lean':(ROOT/f'Sparse/{m}.lean').read_text()
             for m in ['Core','Proof','Caller']}
    files['Sparse/Policy.lean'] = 'import Sparse.Proof\n'+policy
    files['Edit.lean'] = 'import Sparse.Policy\nimport Sparse.Caller\n'+main
    if layout=='whole':
        return {'Edit.lean':'\n'.join(re.sub(r'^import .*\n','',s,flags=re.M) for s in files.values())}
    return files


def write(project, layout, edit):
    for file,text in sources(layout,edit).items():
        path = project/file
        if not path.exists() or path.read_text()!=text:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(text)


def check(project,edit):
    n = 32768
    iset = tuple(range(0,n,8 if edit=='stride' else 16))
    old = initial(n,'random',1)
    mode = 2 if edit=='repeat' else 1
    assert output(project/'.lake/build/bin/edit',cwd=project).strip()==f'{mode} {old} {(old+delta(n,iset))&MASK}'


def run():
    rng = random.Random(202)
    layouts = ['split','whole']
    config = '''name = "sparse"
defaultTargets = ["edit"]
[[lean_lib]]
name = "Sparse"
[[lean_exe]]
name = "edit"
root = "Edit"
'''
    for layout in layouts:
        p = WORK/layout
        p.mkdir(parents=True,exist_ok=True)
        (p/'lakefile.toml').write_text(config)
        shutil.copy(ROOT/'lake-manifest.json',p)
        write(p,layout,'unchanged')
        print(output('lake','build',cwd=p),flush=True)
        check(p,'unchanged')
    with (DATA/'edits.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('round edit layout wall_ns cpu_ns peak_kib rebuilt'.split())
        for i in range(9):
            for edit in rng.sample(EDITS,len(EDITS)):
                for layout in rng.sample(layouts,len(layouts)):
                    p = WORK/layout
                    write(p,layout,edit)
                    log = p/f'{i}-{edit}.log'
                    log.write_text('')
                    times = timed(['lake','build'],p,log)
                    built = re.findall(r'Built (\S+)',log.read_text())
                    assert ('Edit' in built)==(edit!='unchanged'),log.read_text()
                    if layout=='split':
                        assert ('Sparse.Policy' in built)==(edit in ['stride','repeat'])
                        assert not set(built)&{'Sparse.Proof','Sparse.Core','Sparse.Caller'}
                    writer.writerow([i,edit,layout,*times,' '.join(built)])
                    check(p,edit)
                    if edit!='unchanged':
                        write(p,layout,'unchanged')
                        output('lake','build',cwd=p)
                        check(p,'unchanged')
                f.flush()
            print('completed',i,flush=True)


def probes():
    """Replay each selection after timing, with separate copy and validation probes."""
    p = WORK/'split'
    ir = p/'.lake/build/ir'
    rows = []
    for edit in EDITS:
        write(p,'split',edit)
        output('lake','build',cwd=p)
        core = ir/'Sparse/Core.c'
        (p/'probe.c').write_text(instrument(core.read_text()))
        args = shlex.split((p/'.lake/build/bin/edit.rsp').read_text())
        args[args.index(str(core)+'.o.export')] = str(p/'probe.o')
        sp.run([BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-c',p/'probe.c',
                '-o',p/'probe.o'],check=True)
        sp.run([CLANG,'-o',p/'probe',*args],check=True)
        events = output(p/'probe').split()
        expected = {'repeat':['slots32768','bytes32768','snapshot1','copy','release'],
                    'required':['current0','copy']}.get(edit,['current1'])
        assert events[:-3]==expected,events
        rows.append([edit,' '.join(expected),*events[-3:]])
    save('edit-probes.csv','edit events mode old new',rows)
    write(p,'split','unchanged')
    output('lake','build',cwd=p)


def report():
    stats = defaultdict(list)
    with (DATA/'edits.csv').open() as f:
        for r in csv.DictReader(f):
            for phase in ['wall','cpu']:
                stats[r['edit'],phase,r['layout']].append(int(r[phase+'_ns'])/1e6)
    rows = []
    for edit in EDITS:
        for phase in ['wall','cpu']:
            x,y = (stats[edit,phase,k] for k in ['split','whole'])
            rows.append([edit,phase,median(x),median(y),*interval(x,y)])
    save('edit-results.csv','edit measure split_ms whole_ms ratio lo hi effect',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        run()
        probes()
    report()
