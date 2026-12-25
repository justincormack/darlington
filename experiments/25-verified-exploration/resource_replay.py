"""Confirm every storage-constrained delivery at its actual lengths and seeds."""
from results25 import *


def resource_replay():
    for b in range(1, 4):
        for arm in "ABCD":
            chosen = winner(ready(arm, b, DEAD[4], 4), b, 4)
            dense = isinstance(chosen, int)
            d = WORK / ("all" if dense else chosen)
            for seed in (110 + b, 210 + b, 310 + b):
                [(n, pattern, shared, spare, _)] = jobs(4, seed)
                line = f"{chosen if dense else 1} {seed} {n} {pattern} {shared} {spare} 1\n"
                raw = run(d, "./probe", stdin=line)
                slots, detaches, growths, _, _, capacity, _ = map(int, raw.split())
                assert slots <= n
                yield dict(block=b, arm=arm, choice=chosen, seed=seed, length=n, slots=slots,
                           detaches=detaches, growths=growths, capacity=capacity)


if __name__ == "__main__":
    table(DATA / "storage.csv", resource_replay())
