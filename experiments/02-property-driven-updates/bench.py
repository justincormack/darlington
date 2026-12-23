"""Build the same Lean C module at two levels and sample matched rounds."""
import csv
import hashlib
import os
from pathlib import Path
import random
import re
import shlex
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.append(str(ROOT.parents[1]/'scripts'))
from build import BIN, CLANG, machine, output

BUILD = ROOT/'.lake/build'
DATA = ROOT/'data'
DATA.mkdir(exist_ok=True)
MODES = ['snapshot', 'current', 'checked', 'validate']


def instrument(c):
    # Only the diagnostic copy of Core.c is modified. Log events before
    # entering a tail-recursive loop, on the slow path and at final release.
    def patch(pattern, replacement, expected=1):
        nonlocal c
        c, count = re.subn(pattern, replacement, c)
        assert count == expected, (pattern, count)
    c = 'extern int printf(const char *, ...);\n' + c
    patch(r'(sparse_(snapshot|current)\(lean_object\* (\w+), lean_object\* \w+\)\{)',
          r'\1 printf("\2%d ",lean_is_exclusive(\3));', 2)
    patch(r'(\w+ = lean_array_set\((\w+),)',
          r'if (!lean_is_exclusive(\2)) printf("copy "); \1', 2)
    patch(r'(lean_dec_ref\((v_xs_\d+_)\);\nreturn)',
          r'if (lean_is_exclusive(\2)) printf("release "); \1')
    patch(r'((\w+) = lean_byte_array_mk\((\w+)\);)',
          r'printf("slots%zu ", lean_array_capacity(\3)); \1 printf("bytes%zu ",lean_sarray_capacity(\2));')
    return c


def build(target='measure', record=None):
    sp.run(['lake','build',target], check=True)
    src = BUILD/'ir/Sparse/Core.c'
    diag = BUILD/'probe.c'
    diag.write_text(instrument(src.read_text()))
    args = shlex.split((BUILD/f'bin/{target}.rsp').read_text())
    idx = args.index(str(src)+'.o.export')
    log = DATA/((record or target)+'-build.txt')
    with log.open('w') as f:
        print(machine().rstrip(), file=f)
        print('Core.c', hashlib.sha256(src.read_bytes()).hexdigest(), file=f)
        for level in ['1','3','probe']:
            obj = BUILD/f'core{level}.o'
            args[idx] = str(obj)
            cc = [BIN/'leanc', '-c', diag if level=='probe' else src,
                  '-O1' if level=='1' else '-O3','-DNDEBUG','-DLEAN_EXPORTING','-fno-lto','-o',obj]
            if level=='probe' and target=='pipeline':
                caller = BUILD/'ir/Sparse/Caller.c'
                text, count = re.subn(r'(\w+ = lean_array_push\((\w+),)',
                    r'if (!lean_is_exclusive(\2) || lean_array_capacity(\2) <= lean_array_size(\2)) __builtin_trap(); \1',
                    caller.read_text())
                assert count==1
                probe = BUILD/'callerProbe.c'
                probe.write_text(text)
                args[args.index(str(caller)+'.o.export')] = str(BUILD/'callerProbe.o')
                sp.run([BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-c',probe,
                        '-o',BUILD/'callerProbe.o'],check=True)
            link = [CLANG, '-o', BUILD/(target+level), *args, '-fno-lto']
            for cmd in (cc, link):
                print(shlex.join(map(str, cmd)), file=f)
                sp.run(cmd, check=True)
            (BUILD/f'core{level}.asm').write_text(output('objdump','-dr',obj))


def schedules():
    for n in [256,4096,32768,1024,8192]:
        train = n in [256,4096,32768]
        for w in ([0,1,n//16,n//4,n] if train else [n//32,n//8,n//2]):
            yield ('train' if train else 'size', n, 'spread', 'random',
                   [i*n//w for i in range(w)])
        if train:
            yield 'static', n, 'stride16', 'random', list(range(0,n,16))
        if n not in [4096,32768]:
            continue
        w = n//16
        base = list(range(0,n,16))
        yield 'order', n, 'cluster', 'random', list(range(w))
        yield 'order', n, 'shuffle', 'random', random.Random(42).sample(base,w)
        for s in [3,17]:
            yield 'order', n, 'step'+str(s), 'random', [base[i*s%w] for i in range(w)]
        for value in ['zero','max']:
            yield 'values', n, 'spread', value, base
        yield 'repeat', n, 'early', 'random', [base[0]]+base[:-1]
        yield 'repeat', n, 'late', 'random', base[:-1]+[base[0]]


def sample(p, line):
    p.stdin.write(line+'\n')
    p.stdin.flush()
    result = p.stdout.readline().split()
    if not result:
        raise RuntimeError(line[:100])
    return result


def run():
    build()
    rng = random.Random(4711)
    jobs = {}
    for split,n,order,kind,indices in schedules():
        schedule = '-' if split=='static' else ','.join(map(str,indices)) or '_'
        for mode in MODES:
            if mode == 'current' and split=='repeat':
                continue
            for own in (['both'] if mode=='validate' else ['unique','shared']):
                jobs[split,n,len(indices),order,kind,own,mode] = schedule
    keys = ['split','n','writes','order','values','owner','mode']
    seen = {}
    for level in ['probe','1','3']:
        name = 'probes' if level=='probe' else 'O'+level
        with sp.Popen([BUILD/('measure'+level)], text=True, stdin=sp.PIPE, stdout=sp.PIPE) as p, \
                (DATA/(name+'.csv')).open('w') as f:
            write = csv.writer(f,lineterminator='\n').writerow
            write(keys+['round','reps','ns','value','original','events'])
            for r in range(1 if level=='probe' else 14):
                for k in rng.sample(list(jobs),len(jobs)):
                    split,n,w,order,kind,own,mode = k
                    reps = 1 if level=='probe' else max(8,131072//n)
                    ans = sample(p,f'{n} {reps} {kind} {own} {MODES.index(mode)} {jobs[k]}')
                    ns,value,original = map(int,ans[-3:])
                    events = ans[:-3]
                    if mode=='validate':
                        assert value == (reps+3)*(1 if split=='repeat' else 2)
                    else:
                        assert seen.setdefault((k[:5],reps),value)==value
                        assert seen.setdefault((n,kind,own,reps),original)==original
                    if level=='probe':
                        check_events(k,events,reps+3)
                    write([*k,r,reps,ns,value,original,' '.join(events)])
                print(name,r,flush=True)
            p.stdin.close()
            assert p.wait()==0


def check_events(k,events,calls):
    split,n,w,order,kind,own,mode = k
    expected = []
    if mode in ('validate','checked') and w:
        expected += ['slots'+str(n),'bytes'+str(n)]
    if mode!='validate':
        selected = ('snapshot' if split=='repeat' else 'current') if mode=='checked' else mode
        expected.append(selected+str(int(own=='unique')))
        if w and (selected=='snapshot' or own=='shared'):
            expected.append('copy')
            if own=='unique':
                expected.append('release')
    assert events == expected*calls, (k,events,expected)


if __name__=='__main__':
    run()
