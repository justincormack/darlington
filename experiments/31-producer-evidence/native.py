"""Measure the same shared objects used by the validator. First key is baseline."""
import argparse
import hashlib
import json
import os
import platform
import random
import resource
import select
import statistics
import subprocess as sp
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / '.lake/e31'
SEED = 310031
PADS = ('0', '32')
CLASSES = ('short', 'tail', 'stream')
ROUNDS = 11
CUTOFF = 10


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sibling_of(cpu):
    path = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list')
    sib, = set(map(int, path.read_text().strip().split(','))) - {cpu}
    return sib


def busy(cpu):
    line = next(s for s in Path('/proc/stat').read_text().splitlines()
                if s.startswith(f'cpu{cpu} '))
    # Exclude idle, iowait and duplicate guest accounting.
    x = list(map(int, line.split()[1:9]))
    return sum(x)-x[3]-x[4]


def run_test(exe, op, path):
    start = time.monotonic()
    row = dict(sha256=sha(path))
    try:
        proc = sp.run([exe, 'test', op, path], capture_output=True, text=True, timeout=10)
        row.update(status=proc.returncode, error=proc.stderr, calls=int(proc.stdout or 0))
    except sp.TimeoutExpired:
        row.update(status='timeout')
    row['seconds'] = time.monotonic() - start
    return row


def recv(proc):
    if not select.select([proc.stdout], [], [], 10)[0]:
        proc.kill()
        raise TimeoutError()
    text = proc.stdout.readline()
    if not text:
        raise RuntimeError(proc.wait())
    return text.split()


def measure(exe, op, paths, sib, seed):
    keys = list(paths)
    rng = random.Random(seed)
    result = {}
    with sp.Popen([exe, 'time', op, *paths.values()], stdin=sp.PIPE,
                  stdout=sp.PIPE, text=True) as proc:
        addresses = [int(x, 16) for x in recv(proc)]
        assert len(set(addresses)) == len(keys)
        result['address'] = dict(zip(keys, map(hex, addresses)))
        result['classes'] = classes = {}
        for cls in rng.sample(range(3), 3):
            print(cls, file=proc.stdin, flush=True)
            calls, *sizes = map(int, recv(proc))
            rows = []
            classes[CLASSES[cls]] = dict(calls=calls, lengths=sizes, rows=rows)
            valid = 0
            prior = []
            for _ in range(4*ROUNDS):
                # Adjacent accepted rounds reverse each other's random order.
                order = prior[::-1] if valid % 2 else rng.sample(keys, len(keys))
                ticks = busy(sib)
                t = time.monotonic_ns()
                print(1, *(keys.index(k) for k in order), file=proc.stdin, flush=True)
                ns = list(map(int, recv(proc)))
                elapsed = time.monotonic_ns() - t
                used = busy(sib)-ticks
                pct = 1e11 * used / (os.sysconf('SC_CLK_TCK') * elapsed)
                keep = pct <= CUTOFF
                rows.append(dict(order=order, ns=dict(zip(order, ns, strict=True)),
                                 elapsed_ns=elapsed, sibling_ticks=used,
                                 sibling_pct=pct, keep=keep))
                if keep:
                    prior = order
                    valid += 1
                    if valid == ROUNDS:
                        break
            print(0, file=proc.stdin, flush=True)
            print(' ', CLASSES[cls], valid, 'clean rounds of', len(rows), flush=True)
        proc.stdin.close()
        assert not proc.wait(timeout=5)
    return result


def summary(measures, keys):
    median = statistics.median
    results = {}
    for key in keys:
        classes = {}
        for pad, entry in measures.items():
            for cls, v in entry['classes'].items():
                rows = [r['ns'] for r in v['rows'] if r['keep']]
                if not rows:
                    raise RuntimeError(f'no usable rounds at {pad}/{cls}')
                a = [r[key]/v['calls'] for r in rows]
                ratios = [r[key]/r[keys[0]] for r in rows]
                mid = median(ratios)
                classes[f'{pad}/{cls}'] = dict(n=len(a), ns=median(a),
                    ns_mad=median(abs(x-median(a)) for x in a),
                    ratio=mid, ratio_mad=median(abs(x-mid) for x in ratios))
        results[key] = dict(worst=max(v['ratio'] for v in classes.values()), cells=classes)
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('op', choices=['pair','bitmap'])
    ap.add_argument('keys', nargs='+')
    ap.add_argument('--cpu', type=int, default=7)
    ap.add_argument('--test-only', action='store_true')
    ap.add_argument('--output', type=Path)
    args = ap.parse_args()
    assert len(set(args.keys)) == len(args.keys)
    prefix = 'tests' if args.test_only else 'native'
    out = args.output or HERE / f'data/{prefix}-{args.op}.json'
    out.parent.mkdir(exist_ok=True, parents=True)
    os.sched_setaffinity(0, {args.cpu})
    resource.setrlimit(resource.RLIMIT_CORE, (0,0))
    sib = sibling_of(args.cpu)
    exe = WORK / f'harness-{args.op}'
    flags = ['gcc', '-O3', '-Wall', '-Wextra', '-Werror', '-march=x86-64-v3',
             'native.c', 'probe.S', '-ldl', '-o']
    sp.run([*flags, exe], cwd=HERE, check=True)
    data = dict(op=args.op, keys=args.keys, cpu=args.cpu, sibling=sib,
                cpu_name=next(s.split(': ')[1] for s in Path('/proc/cpuinfo').read_text()
                              .splitlines() if s.startswith('model name')),
                kernel=platform.release(), compiler=sp.getoutput('gcc --version').splitlines()[0],
                exe_hash=sha(exe), flags=flags, seed=SEED, cutoff_pct=CUTOFF,
                hz=os.sysconf('SC_CLK_TCK'), start=time.time())
    data['tests'] = tests = {}
    for k in args.keys:
        tests[k] = {p: run_test(exe,args.op,WORK/k/f'{p}.so') for p in PADS}
    good = [k for k, obs in tests.items() if all(v['status']==0 for v in obs.values())]
    print('Passing keys', good, flush=True)
    out.write_text(json.dumps(data, indent=1)+'\n')
    if not args.test_only:
        assert args.keys[0] in good, 'reference failed'
        data['measures'] = {}
        for p in PADS:
            paths = {k: WORK/k/f'{p}.so' for k in good}
            assert all(sha(v) == tests[k][p]['sha256'] for k, v in paths.items())
            print('Pad',p,flush=True)
            data['measures'][p] = measure(exe, args.op, paths, sib, SEED+int(p))
            assert all(sha(v) == tests[k][p]['sha256'] for k, v in paths.items())
            out.write_text(json.dumps(data, indent=1)+'\n')
        data['summary'] = summary(data['measures'], good)
        for k, v in data['summary'].items():
            print(k,round(v['worst'],4))
    data['end'] = time.time()
    out.write_text(json.dumps(data, indent=1)+'\n')


if __name__ == '__main__':
    main()
