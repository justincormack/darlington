"""Local native controls, using the pinned Lean compiler and bundled Clang."""
import csv
import os
from pathlib import Path
import re
import sys
from statistics import median
from collections import defaultdict

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'scripts'))
from build import ROOT, BIN, LEAN, timed, output, machine

P = ROOT/'.lake/primitives'
P.mkdir(parents=True,exist_ok=True)
DATA = HERE/'data'
os.environ['LEAN_PATH'] = str(P)
cost = []


def save(name,head,rows):
    with (DATA/(name+'.csv')).open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)


def record(part,target,cmd):
    cost.append([part,target,*timed(cmd,HERE,P/'build.log')])


def emit(mod):
    record(mod,'lean',[LEAN,mod+'.lean','-o',P/(mod+'.olean'),'-c',P/(mod+'.c')])
    (P/(mod+'.ir')).write_text(output(LEAN,'-Dtrace.compiler.ir.result=true',mod+'.lean',cwd=HERE))


def native(name,sources,target):
    flags = ['-O1' if target=='O1' else '-O3','-DNDEBUG','-DLEAN_EXPORTING','-fno-lto']
    if target=='popcnt':
        flags.append('-mpopcnt')
    exe = P/(name+target)
    objs = []
    for src in sources:
        obj = P/(src.stem+target+'.o')
        record(src.name,target,[BIN/'leanc',*flags,'-c',src,'-o',obj])
        objs.append(obj)
    record('link',target,[BIN/'leanc',*objs,'-o',exe])
    return exe


def disassemble(exe,fn):
    asm = output('objdump','--no-show-raw-insn','--disassemble='+fn,exe)
    assert '<'+fn+'>:' in asm,fn
    (P/(exe.name+'-'+fn+'.asm')).write_text(asm)
    return asm


def ops():
    (DATA/'host.txt').write_text(machine().rstrip()+'\n')
    emit('Ops')
    for _ in range(5):
        record('Identities','check',[LEAN,'Identities.lean'])
    rows,summary = [],[]
    for target in ['O1','O3','popcnt']:
        if target=='popcnt' and 'popcnt' not in Path('/proc/cpuinfo').read_text():
            continue
        exe = native('ops',[P/'Ops.c',HERE/'builtins.c',HERE/'ops_main.c'],target)
        values = defaultdict(list)
        for line in output(exe).splitlines():
            r,fn,n,t,h = line.split(',')
            assert len(values[fn])==int(r)
            values[fn].append(int(t)/int(n))
            rows.append([target,r,fn,n,t,h])
        assert len(values)==21
        for fn,v in sorted(values.items()):
            assert len(v)==14
            asm = disassemble(exe,fn)
            calls = re.findall(r'\b(?:callq?|jmpq?)\s+[^<\n]+<([^>+]+)>',asm)
            if fn in ['rot_fix','sat_fix','pop_fix','clz_fix']:
                assert not calls,(target,fn,calls)
            summary.append([target,fn,median(v[5:]),sorted(v[5:])[1],sorted(v[5:])[7],' '.join(calls)])
    save('instructions','target round fn count ns checksum',rows)
    save('instructions-summary','target fn ns lo hi calls',summary)
    save('instructions-build','module target wall_ns cpu_ns rss_kib',cost)


if __name__=='__main__':
    ops()
