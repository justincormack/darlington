"""Build, verify and measure the source-to-C families, one at a time."""
import argparse
import csv
import json
import random
import re
import shutil
import subprocess

from analyse import analyse
from verify import verify

from build import ROOT, OUT, LEAN, Release, machine, output, sha, timed

LEVELS = '0123sz'


def tests(family, variants, path, harness):
    # Only the external symbol must be removed to link several candidates.
    text = harness.split('import Candidate')[1].split('def sample')[0]
    for name, source in variants.items():
        text += f'namespace {name}\n' + source.replace('export darlington_kernel, ', '') + f'end {name}\n'
    proof = ROOT / 'Proofs' / (family + '.lean')
    if proof.exists():
        text += proof.read_text()
    text += """
def main : IO Unit := do
  let edge : List (List UInt64) := [[], [0], [1], [2], [0, 0], [1, 3], [2, 4],
    [0xffffffffffffffff, 0xfffffffffffffffe, 0x8000000000000000, 0, 1]]
  for xs in edge ++ (List.range 256).map (fun i => inputs (i % 97) (42 + i.toUInt64)) do
"""
    if family == 'Update':
        text += '''
    let expected := xs.zipIdx.map fun (x, i) => if i % 16 == 0 then x + 1 else x
    let xs := xs.toArray
    unless (R.kernel xs).toList == expected do throw (IO.userError "incorrect sparse update")
'''
    for name in variants:
        if name != 'R':
            text += f'    unless R.kernel xs == {name}.kernel xs do throw (IO.userError "{name} mismatch")\n'
    text += '  IO.println "264 cases passed"\n'
    (path/'Test.lean').write_text(text)
    log = path/'checks.log'
    log.write_text('')
    print('check ns, CPU ns, KiB', timed([LEAN, '-c', 'Test.c', 'Test.lean'], path, log))
    timed(['leanc', '-O2', 'Test.c', '-o', 'test'], path, log)
    print(log.read_text().strip(), output(path/'test').strip())


def ownership(rel, path):
    # Instrument a separate object. Fail before executing the kernel if
    # any non-empty input has the wrong sharing state.
    c = (path/'Candidate.c').read_text()
    pattern = r'((?:uint64_t|lean_object\*) darlington_kernel\(lean_object\* (\w+)\)\{)'
    for mode in ('unique', 'shared'):
        def guard(m):
            return m[1] + f'\nif (lean_is_exclusive({m[2]}) != {int(mode == "unique")}) __builtin_trap();'
        code, count = re.subn(pattern, guard, c)
        assert count == 1
        if path.parent.name == 'Update':
            copies = int(mode == 'shared' or path.name == 'R')
            code = 'static unsigned copies;\n' + code
            code, count = re.subn(r'(\w+ = lean_array_set\((\w+),)',
                                  r'copies += !lean_is_exclusive(\2);\n\1', code)
            assert count == 1
            code, count = re.subn(r'(darlington_kernel\(lean_object\* \w+\)\{[^}]+?)(return \w+;)',
                                  rf'\1if (copies != {copies}) __builtin_trap(); copies = 0;\n\2', code)
            assert count == 1
        (path/'probe.c').write_text(code)
        output(*rel.compile(path/'probe.c', '3', path/'probe.o'))
        output(*rel.link(path/'probe.o', path/'probe'))
        output(path/'probe', '256', '20', mode)
        print(path.name, mode, 'entry ownership verified')


def prepare(family):
    path = OUT/family
    path.mkdir(parents=True, exist_ok=True)
    variants = {f.stem: f.read_text() for f in sorted((ROOT/'Benchmarks'/family).glob('*.lean'))}
    harness_path = ROOT/'Benchmarks'/(family+'Main.lean')
    harness = (harness_path if harness_path.exists() else ROOT/'Main.lean').read_text()
    (path/'machine.txt').write_text(machine())
    tests(family, variants, path, harness)
    rel = Release(path/'release', variants['R'], harness)
    log = path/'commands.log'
    log.write_text('')
    configs = {'Lake': rel.exe}
    sizes = {}
    for v, source in variants.items():
        d = path/v
        d.mkdir(exist_ok=True)
        (d/'Candidate.lean').write_text(source)
        timed(rel.emit(d), d, log)
        c = d/'Candidate.c'
        if v == 'R':
            assert sha(c) == sha(rel.ir/'Candidate.c')
        trace = output(LEAN, '-Dtrace.compiler.ir.result=true', 'Candidate.lean', cwd=d)
        assert 'def kernel ' in trace
        (d/'Candidate.ir').write_text(trace)
        ownership(rel, d)
        for level in LEVELS:
            name = v+level
            exe, obj = path/name, d/(level+'.o')
            timed(rel.compile(c, level, obj), d, log)
            timed(rel.link(obj, exe), d, log)
            (d/(level+'.asm')).write_text(output('objdump', '-dr', obj))
            assert ' T darlington_kernel' in output('nm', exe)
            size = sum(int(row.split()[1]) for row in output('size', '-A', obj).splitlines()
                       if row.startswith('.text'))
            sizes[name] = [sha(c), c.stat().st_size, size, exe.stat().st_size, sha(obj)]
            configs[name] = exe
    assert sha(rel.ir/'Candidate.c.o.export') == sizes['R3'][-1]
    print('O3 release object matches manual')
    return path, rel, variants, configs, sizes


def measure(family):
    path, rel, variants, configs, sizes = prepare(family)
    raw = path/'raw'
    raw.mkdir(exist_ok=True)
    shutil.copy(path/'machine.txt', raw/'machine.txt')
    (raw/'sizes.json').write_text(json.dumps(sizes, indent=2) + '\n')
    log = path/'commands.log'
    rng = random.Random(4711)
    seen = {}
    rounds = range(14)
    modes = ['unique', 'shared']
    workloads = [(n, mode) for n in (256, 4096, 32768) for mode in modes]
    with (raw/'runtime.csv').open('w') as f:
        write = csv.writer(f, lineterminator='\n').writerow
        write(['round', 'size', 'mode', 'config', 'reps', 'ns', 'result', 'original'])
        for i in rounds:
            rng.shuffle(workloads)
            for n, mode in workloads:
                reps = 524288 // n
                for key in rng.sample(list(configs), len(configs)):
                    args = [configs[key], str(n), str(reps), mode]
                    ns, value, original = map(int, output(*args).split())
                    assert seen.setdefault(n, value) == value
                    assert seen.setdefault((n, mode), original) == original
                    assert (original == 0) == (mode == 'unique')
                    write([i, n, mode, key, reps, ns, value, original])
            print('runtime', i, flush=True)
    # Whole-process diagnostics, including setup. Never used as kernel counts.
    with (raw/'perf.txt').open('w') as f:
        for v in variants:
            for mode in modes:
                cmd = ['perf', 'stat', '-x,', '-e', 'cycles,instructions,branches,branch-misses',
                       configs[v+'3'], '4096', '128', mode]
                print(v+'3', mode, file=f, flush=True)
                if shutil.which('perf'):
                    subprocess.run(cmd, stdout=f, stderr=f)

    clean = path/'replay'
    clean.mkdir(exist_ok=True)
    shutil.copy(rel.path/'Main.lean', clean)
    setup = json.loads((rel.ir/'Main.setup.json').read_text())
    setup['importArts']['Candidate'] = [[str(clean/'Candidate.olean')]]
    (clean/'Main.setup.json').write_text(json.dumps(setup))
    main = [LEAN, 'Main.lean', '-o', 'Main.olean', '-i', 'Main.ilean', '-c', 'Main.c',
            '--setup', 'Main.setup.json', '--json']
    harness = rel.compile(clean/'Main.c', '3', clean/'Main.o')
    with (raw/'build.csv').open('w') as f:
        write = csv.writer(f, lineterminator='\n').writerow
        write(['round', 'config', 'phase', 'wall_ns', 'cpu_ns', 'rss_kib'])
        for i in rounds:
            for v in rng.sample(list(variants), len(variants)):
                d = path/v
                temp = d/'timed'
                temp.mkdir(exist_ok=True)
                write([i, v, 'lean', *timed(rel.emit(temp), d, log)])
                assert sha(temp/'Candidate.c') == sizes[v+'3'][0]
            for key in rng.sample(list(sizes), len(sizes)):
                v, level = key
                d = path/v
                obj, exe = clean/'Candidate.o', clean/'bench'
                # Independent full serial replay. Lean does not consult Lake's cache.
                shutil.copy(d/'Candidate.lean', clean)
                lean_time = timed(rel.emit(clean), clean, log)
                assert sha(clean/'Candidate.c') == sha(d/'Candidate.c') == sizes[key][0]
                c_time = timed(rel.compile(d/'Candidate.c', level, obj), clean, log)
                main_time = timed(main, clean, log)
                assert sha(clean/'Main.c') == sha(rel.ir/'Main.c')
                harness_time = timed(harness, clean, log)
                link_time = timed(rel.link(obj, exe), clean, log)
                for phase, times in zip(('cleanLean', 'c', 'main', 'harness', 'link'),
                                        (lean_time, c_time, main_time, harness_time, link_time)):
                    write([i, key, phase, *times])
            print('build', i, flush=True)
            f.flush()


def summarise(family):
    path = OUT/family
    verify(family, path/'raw')
    analyse(family, path/'raw', path/'tables')
    print('Tables:', path/'tables')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['inspect', 'run', 'summarise'])
    parser.add_argument('family', choices=['Fusion', 'Reduction', 'Update', 'Expression'])
    args = parser.parse_args()
    if args.action == 'inspect':
        prepare(args.family)
    else:
        if args.action == 'run':
            measure(args.family)
        summarise(args.family)
