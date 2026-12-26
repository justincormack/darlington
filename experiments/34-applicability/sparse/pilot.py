"""Measure E02 on both links, independent processes per placement and seed."""
import csv
import ctypes as c
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
REPS = (5, 5, 3, 150)
BATCHES = (34021, 34043)
LINKS = ('libb.so', 'libb2.so')
CPU = 4
SIBLING = 12

def oracle(profile, seed):
    n = 1024 if profile == 3 else 32768
    mask = (1 << 64) - 1
    before = after = 0
    for i in range(n):
        seed = (seed * 6364136223846793005 + 1442695040888963407) & mask
        before = (31*before + seed) & mask
        after = (31*after + seed + (profile == 2 or i%16 == 0)) & mask
    return (31*before + after) & mask

def sibling_active():
    for row in Path('/proc/stat').read_text().splitlines():
        key, *ticks = row.split()
        if key == f'cpu{SIBLING}':
            return sum(int(ticks[i]) for i in (0,1,2,5,6,7))
    raise ValueError(SIBLING)

if len(sys.argv) == 1:
    with open('pairs.csv', 'w') as f:
        print('link,batch,pair,profile,reps,seed,first,snapshot_ns,current_ns,digest,sibling_ticks',file=f,flush=True)
        for link in LINKS:
            for batch in BATCHES:
                subprocess.run([sys.executable, __file__, link, str(batch)], stdout=f, check=True)
    rows = list(csv.DictReader(open('pairs.csv')))
    print('link seed   current/snapshot by profile 0, 1, 2, 3')
    for link in LINKS:
        for batch in BATCHES:
            vals = [statistics.median(int(r['current_ns'])/int(r['snapshot_ns'])
                      for r in rows if r['link']==link and int(r['batch'])==batch and int(r['profile'])==p)
                    for p in range(4)]
            print(link,batch,*(f'{v:.4f}' for v in vals))
    print(len(rows), 'pairs,',sum(int(r['sibling_ticks'])>0 for r in rows),'with sibling activity')
    sys.exit()

os.sched_setaffinity(0, {CPU})
link = sys.argv[1]
batch = int(sys.argv[2])
rng = random.Random(batch)
lib = c.CDLL('./' + link)
lib.initB.restype = None
lib.initB()
run = lib.runB
run.argtypes = [c.c_int, c.c_int, c.c_uint64, c.c_int]
run.restype = c.c_uint64
out = csv.writer(sys.stdout, lineterminator='\n')
for p, reps in enumerate(REPS):
    expected = oracle(p,batch)
    for fast in (0,1):
        assert run(fast,p,batch,1) == expected
        run(fast,p,batch,reps)
for pair in range(15):
    for p in rng.sample(range(4),4):
        reps = REPS[p]
        seed = rng.getrandbits(64)
        order = rng.sample([0,1], 2)
        ns, digests = [0,0], [0,0]
        ticks = sibling_active()
        for f in order:
            start = time.perf_counter_ns()
            digests[f] = run(f,p,seed,reps)
            ns[f] = time.perf_counter_ns() - start
        ticks = sibling_active() - ticks
        assert digests[0] == digests[1]
        out.writerow([link,batch,pair,p,reps,seed,order[0],*ns,digests[0],ticks])
