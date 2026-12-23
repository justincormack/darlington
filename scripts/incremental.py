"""Measure ordinary Lake edits on private copies of the fusion candidates."""
import csv
import random
from build import ROOT, OUT, Release, timed, sha


def run():
    rng = random.Random(4711)
    path = OUT/'Fusion'
    releases = {}
    with (path/'raw/incremental.csv').open('w') as f:
        write = csv.writer(f, lineterminator='\n').writerow
        write(['round', 'variant', 'build', 'wall_ns', 'cpu_ns', 'rss_kib'])
        for i in range(14):
            for v in rng.sample('RD', 2):
                src = (ROOT/'Benchmarks/Fusion'/(v+'.lean')).read_text()
                if i == 0:
                    releases[v] = Release(path/('incremental'+v), src, (ROOT/'Main.lean').read_text())
                rel = releases[v]
                write([i, v, 'unchanged', *timed(['lake', 'build'], rel.path, rel.log)])
                # Change the initial accumulator, producing a new value every round.
                before = sha(rel.ir/'Candidate.c.o.export')
                assert src.endswith(' 0\n')
                (rel.path/'Candidate.lean').write_text(src[:-2] + f'{i+1}\n')
                write([i, v, 'edit', *timed(['lake', 'build'], rel.path, rel.log)])
                assert before != sha(rel.ir/'Candidate.c.o.export')


if __name__ == '__main__':
    run()
