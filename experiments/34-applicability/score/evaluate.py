"""Native evaluator. Input order is fixed independently of any route."""
import csv
import datetime
import hashlib
import json
import os
import random
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
TRUTH = json.loads(Path('../data/truth.json').read_text())
MIX = [k for m in ('east', 'west', 'north') for k, (_, _, v) in TRUTH.items()
       if k.startswith(m+'.') and v == 'yes']
REPS = {'pack': (180, 480000, 210), 'update': (5, 5, 3)}
CPU = 6

def build():
    paths = ['driver.c', '../data/truth.json', 'evaluate.py']
    for link, suffix in enumerate(('', '2'), 1):
        libs = [f'../compact/liba{suffix}.so', f'../sparse/libb{suffix}.so']
        driver = f'driver{link}'
        subprocess.run(['gcc', '-O2', '-Wall', '-Wextra', '-o', driver, 'driver.c',
                        *libs], check=True)
        paths += [driver, *libs]
    return {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}

def ticks():
    for row in Path('/proc/stat').read_text().splitlines():
        if row.startswith('cpu14 '):
            return sum(int(row.split()[i]) for i in (1,2,3,6,7,8))
    raise RuntimeError('No sibling stats')

def launch(link):
    return subprocess.Popen([f'./driver{link}'], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, text=True)

def close(proc):
    proc.stdin.close()
    assert proc.wait() == 0

def run(proc, link, sites, fast, seeds):
    child = proc or launch(link)
    print(len(sites), file=child.stdin)
    for s, seed in zip(sites, seeds, strict=True):
        op, p, verdict = TRUTH[s]
        assert verdict == 'yes' and s in MIX
        print(int(op == 'update'), int(s in fast), p, REPS[op][p], seed,
              file=child.stdin)
    child.stdin.flush()
    vals = list(map(int, child.stdout.readline().split()))
    if not proc:
        close(child)
    assert len(vals) == 2+2*len(sites) and sum(vals[2::2]) == vals[0]
    return vals

def bench(out, link, batch, plans):
    rng = random.Random(batch)
    proc = launch(link)
    for i in range(11):
        mode = 'warmup' if i == 0 else 'fresh' if i == 10 else 'warm'
        for name in rng.sample(list(plans), len(plans)):
            sites, fast = plans[name]
            seeds = [rng.getrandbits(64) for s in sites]
            first = rng.randrange(2)
            before = ticks()
            vals = {}
            for arm in (first, 1-first):
                vals[arm] = run(None if mode == 'fresh' else proc, link, sites,
                                fast if arm else (), seeds)
            active = ticks() - before
            a, b = vals[0], vals[1]
            assert a[3::2] == b[3::2]
            out.writerow([link, batch, mode, i, name, first, active, *a[:2], *b[:2],
                          *(' '.join(map(str, seq)) for seq in
                            (seeds, a[2::2], b[2::2], a[3::2]))])
    close(proc)

def classify(x, y):
    if max(x,y) < .95:
        return 'win'
    if min(x,y) > 1.05:
        return 'loss'
    if min(x,y) >= .95 and max(x,y) <= 1.05:
        return 'tie'
    return 'unresolved'

def summary(path, plans):
    rows = list(csv.DictReader(open(path+'.csv')))
    result = {}
    for name in plans:
        medians = [statistics.median(int(r['new_ns'])/int(r['base_ns']) for r in rows
                   if r['name']==name and r['mode']=='warm' and r['link']==link)
                   for link in ('1','2')]
        result[name] = [*medians, classify(*medians)]
        print(name, *result[name])
    return result

def cpu():
    return sum(sum(resource.getrusage(who)[:2]) for who in
               (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))

def measure(path, plans, batches):
    os.sched_setaffinity(0, {CPU})
    assert Path('/sys/devices/system/cpu/cpu6/topology/thread_siblings_list').read_text().strip() == '6,14'
    start = time.monotonic(), cpu()
    meta = dict(utc=datetime.datetime.now(datetime.UTC).isoformat(), hashes=build(),
                plans=plans, reps=REPS, cpu=CPU, batches=batches)
    with open(path+'.csv', 'w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('link batch mode pair name first sibling_ticks base_ns base_kib new_ns new_kib seeds base_sites_ns new_sites_ns digests'.split())
        for link, batch in enumerate(batches, 1):
            bench(out, link, batch, plans)
    meta.update(wall_s=time.monotonic()-start[0], cpu_s=cpu()-start[1],
                summary=summary(path, plans))
    Path(path+'.json').write_text(json.dumps(meta, indent=2)+'\n')

if __name__ == '__main__':
    assert sys.argv[1:] == ['screen']
    plans = {s: ([s], [s]) for s in MIX}
    plans.update({'same.'+s: ([s], []) for s in MIX})
    measure('screen', plans, [87131, 278441])
