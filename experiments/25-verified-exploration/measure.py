from common import *

# n, reset pattern, retained, spare, calls
PILOT = [(8192, p, h, 0, 6) for p, h in [(1, 0), (2, 1), (3, 0), (2, 0)]] + [
    (31, 2, 0, 0, 800),
    (32769, 0, 1, 1, 2),
]


def sibling(cpu):
    t = list(map(int, Path("/proc/stat").read_text().splitlines()[cpu + 9].split()[1:9]))
    return sum(t) - sum(t[3:5])


def timed(d, ids, jobs, seed, reps=5, cpu=4):
    rng = random.Random(seed)
    lines = []
    tags = []
    for r in range(-1, reps):
        pairs = list(it.product(ids, range(len(jobs))))
        rng.shuffle(pairs)
        for i, j in pairs:
            lines.append((i, seed, *jobs[j]))
            tags.append((r, j))
    t = sibling(cpu)
    rows = bench(d, lines, cpu)
    return dict(
        seed=seed,
        jobs=jobs,
        raw=[(*tag, *row) for tag, row in zip(tags, rows)],
        busy=sibling(cpu) - t,
        wall=CLOCK[-1]["wall"],
    )


def med(row, i, j, base=None):
    vals = {(r, k): ns for r, t, k, ns, *_ in row["raw"] if r >= 0 and t == j}
    return st.median(
        x / (vals[r, base] if base is not None else row["jobs"][j][-1])
        for (r, k), x in vals.items()
        if k == i
    )


def edges(d, ids):
    jobs = [
        (i, 17, n, p, h, h, 1)
        for i in ids
        for n in [*range(18), 31, 32, 33, 63, 64, 65, 257]
        for p in range(6)
        for h in range(2)
    ]
    return sha(str(bench(d, jobs)))
