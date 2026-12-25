"""Pilot only. Hold out other seeds and sizes for the search comparison."""
import json
import os
import platform
import random
import time
from pathlib import Path

from common import DATA, WORK, TASKS, digest, run, save
from oracle import expected

CPU = 4
SIBLING = 12
SEEDS = [220003 + i*947 for i in range(10)]
ORDER = 220113


def sibling():
    line = next(l for l in Path('/proc/stat').read_text().splitlines() if l.startswith(f'cpu{SIBLING} '))
    return list(map(int, line.split()[1:9]))


def trial(task, name, seed, sums, small=False):
    args = ['./bench', str(seed)] + (['small'] if small else [])
    p, _ = run(WORK / task / name, args)
    assert not p.stderr, p.stderr[:500]
    rows = [tuple(map(int, l.split())) for l in p.stdout.splitlines()]
    assert [(i,z) for i,z,_ in rows] == list(enumerate(sums)), (task, name, seed, rows, sums)
    return [dt for _,_,dt in rows]


def measure(build_file="builds.json", output="times.json", tasks=TASKS, seeds=SEEDS, order_seed=ORDER):
    os.sched_setaffinity(0, {CPU})
    start = time.monotonic()
    topology = Path(f'/sys/devices/system/cpu/cpu{CPU}/topology/thread_siblings_list').read_text().strip()
    assert topology == f'{CPU},{SIBLING}'
    builds = json.loads((DATA / build_file).read_text())['builds']
    edge = {t:expected(t, 0, True) for t in tasks}
    for b in builds:
        task, key = b['task'], b['name']
        assert digest((WORK/task/key/'bench').read_bytes()) == b['files']['bench']
        trial(task, key, 0, edge[task], True)
    print(len(builds), 'passed small cases', flush=True)
    sums = {t:[expected(t,s) for s in seeds] for t in tasks}
    rng = random.Random(order_seed)
    cases = [(r['task'],r['name']) for r in builds if r['name'] != 'baseline']
    rows = []
    for rep, seed in enumerate(seeds):
        for task, name in rng.sample(cases, len(cases)):
            order = rng.sample(['baseline', name], 2)
            before = sibling()
            ns = {key:trial(task, key, seed, sums[task][rep]) for key in order}
            ticks = [b-a for a,b in zip(before, sibling())]
            rows.append(dict(rep=rep, task=task, name=name, order=order, ns=ns, sibling=ticks))
        print('round', rep, flush=True)
    model = next(l.split(':')[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines()
                 if l.startswith('model name'))
    save(output, dict(rounds=rows, seeds=seeds, edge=edge, sums=sums, cpu=CPU,
                            processor=model, sibling=SIBLING, wall=time.monotonic()-start,
                            host=platform.platform(), shuffle=order_seed,
                            builds=digest((DATA/build_file).read_bytes())))


if __name__ == '__main__':
    measure()
