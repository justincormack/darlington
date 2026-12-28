#!/usr/bin/env python3
import argparse, os, random, statistics, subprocess
from pathlib import Path
from oracle import workload, N

HERE = Path(__file__).resolve().parent

def build(src, out):
    out.mkdir(parents=True, exist_ok=True)
    def run(*args):
        subprocess.run(args, check=True, cwd=out)
    if src.suffix == '.rs':
        run('rustc', '--crate-name', 'worker', '--edition=2021', '--crate-type', 'lib',
            '--emit=obj', '-O', '-Cpanic=abort', src.resolve(), '-o', 'worker.o')
    else:
        run('gcc', '-c', src.resolve(), '-o', 'worker.o')
    run('gcc', '-O3', '-c', HERE/'driver.c', HERE/'adapter.c')
    for shift in (0,32):
        run('gcc', '-c', f'-DSHIFT={shift}', HERE/'pad.S', '-o', 'pad.o')
        run('gcc', '-no-pie', 'driver.o', 'adapter.o', 'pad.o', 'worker.o', '-o', f'bench{shift}')

def measure(binary, rows, repeat, diagnostics=False):
    lines = subprocess.check_output([binary, str(repeat), str(int(diagnostics))],
                                    input=rows, timeout=15).decode().splitlines()
    return {k: int(v) for k,v in (line.split() for line in lines)}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--train', action='store_true', required=True)
    p.add_argument('--cpu', type=int, default=3)
    p.add_argument('--out', type=Path, default=Path('build'))
    p.add_argument('src', nargs='+', type=Path)
    a=p.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    dirs=[a.out/str(i) for i in range(len(a.src))]
    for src,out in zip(a.src,dirs):
        build(src,out)
    rng=random.Random(35210)
    rows=workload(35210, 3*N//4)
    for shift in (0,32):
        times=[[] for src in a.src]
        for block in range(3):
            for i in rng.sample(range(len(dirs)), len(dirs)):
                t=next(iter(measure(dirs[i]/f'bench{shift}', rows, 256).values()))
                times[i].append(t/(4096*256))
        for src,ts in zip(a.src,times):
            print(shift, src, '%.3f ns/call'%statistics.median(ts),
                  '%.1f%% of first'%(100*statistics.median(x/y for x,y in zip(ts,times[0]))))

if __name__=='__main__':
    main()
