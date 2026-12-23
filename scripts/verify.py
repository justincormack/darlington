"""Check retained samples against an independent implementation of each task."""
import csv
import json
import sys
from functools import lru_cache, reduce
from operator import xor

from analyse import ROOT

MASK = (1 << 64) - 1


def compute(family, xs):
    if family == 'Fusion':
        return sum(x*x for x in xs if x % 2 == 0)
    if family == 'Expression':
        return sum((x+7)*(x+11)+x*13 for x in xs)
    if family == 'Update':
        return sum(xs) + (len(xs)+15)//16
    if family == 'Reduction':
        return reduce(lambda h, x: (h * 16777619 & MASK) ^ x, xs, 0)
    raise ValueError(family)


@lru_cache(None)
def expected(family, size, reps):
    result = original = 0
    for seed in range(42, 42 + reps + 3):
        state = seed
        xs = []
        for _ in range(size):
            state = (6364136223846793005 * state + 1442695040888963407) & MASK
            xs.append(state >> 32)
        xs.reverse()
        result += compute(family, xs)
        original += reduce(xor, xs, 0)
    return result & MASK, original & MASK


def verify(family, raw=None):
    raw = raw or ROOT/'raw'/family
    configs = set(json.loads((raw/'sizes.json').read_text())) | {'Lake'}
    variants = 'RAD' if family == 'Reduction' else 'RD'
    assert configs == {v+l for v in variants for l in '0123sz'} | {'Lake'}
    missing = {(i, n, mode, key) for i in range(14) for n in [256, 4096, 32768]
               for mode in ['shared', 'unique'] for key in configs}
    count = len(missing)
    for r in csv.DictReader((raw/'runtime.csv').read_text().splitlines()):
        n, mode = int(r['size']), r['mode']
        missing.remove((int(r['round']), n, mode, r['config']))
        assert int(r['reps']) * n == 524288
        result, original = expected(family, n, int(r['reps']))
        assert int(r['result']) == result, r
        assert int(r['original']) == (original if mode == 'shared' else 0), r
    assert not missing, missing
    print(f'{family}: {count} runtime samples verified')


if __name__ == '__main__':
    for family in sys.argv[1:] or sorted(p.name for p in (ROOT/'raw').iterdir() if p.is_dir()):
        verify(family)
