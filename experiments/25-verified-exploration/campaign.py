from universe import *
from individual import copy, cf, tempfile, json
from agents import packet, CHECK
from fingerprint import inspect

DEAD = [140, 165, 190, 215, 240, 265, 300]
JOBS = [
    [(131071, 2, 0, 0, 1)],
    [(17, 2, 0, 0, 500), (35, 1, 1, 0, 250)],
    [(8193, 1, 0, 0, 4)],
    [(8193, 2, 1, 0, 4), (8193, 3, 0, 0, 4)],
    [(8193, 1, 1, 1, 4)],
    [(8193, 2, 0, 0, 4)],
    [(8193, p, h, h, 3) for p, h in [(0, 1), (1, 1), (2, 1), (3, 0)]],
]
DESC = [
    "large throughput",
    "short latency",
    "rare resets",
    "frequent and clustered",
    "new backing storage <= n slots, shared input with 4x capacity",
    "linked code <= 2970 bytes including fallback and exported wrapper",
    "changed caller mix",
]


def jobs(q, seed):
    return [(n + (seed // 100 - 1) * 2, p, h, s, k) for n, p, h, s, k in JOBS[q]]


NAMES = list(map(name, U)) + ["starter"]
NATIVE = read(DATA / "native.json.gz")
IDS = list({r["hash"]: i for i, r in reversed(list(enumerate(NATIVE)))}.values())[::-1]


def quality(row, i, base=200):
    return st.geometric_mean(med(row, i, j, base) for j in range(len(row["jobs"])))


def allowed(i, q):
    if q == 5:
        return NATIVE[i]["size"] <= 2970
    if q == 4:
        return i == 200 or U[i][1] == "full"
    return True


def training(b):
    seed = 110 + b
    rows = [timed(WORK / "all", IDS, jobs(q, seed), seed, 3) for q in range(7)]
    write(DATA / f"train{b}.json.gz", rows)
    print(b, sum(r["wall"] for r in rows), flush=True)


def ranking(row, q):
    return sorted([i for i in IDS if allowed(i, q)], key=lambda i: quality(row, i))


if __name__ == "__main__":
    for b in range(1, 4):
        training(b)
