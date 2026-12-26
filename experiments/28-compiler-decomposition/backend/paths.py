"""Registered post-study control on the bundled allocation path."""

from summaries import *
import summaries as summary

TEST = (671, 673, 677, 683, 691)
MODES = {
    "O0": ["-O0"],
    "O3": ["-O3"],
    "O0-opt": ["-O0", "-optimize-regalloc=true"],
    "O3-fastRA": ["-O3", "-optimize-regalloc=false"],
    "O0-sel": ["-O0", "-fast-isel=false"],
}


def collect():
    sibling = native().sibling
    rows = {}
    jobs = []
    BACK.update(MODES)
    start = time.time()
    for s in list(TASK)[:-1]:
        d = W / s
        ref = read(D / (s + ".json.gz"))
        for k in MODES:
            r = rows[s + "/" + k] = {}
            if k in ["O0", "O3"]:
                r.update(ref["F-" + k])
                dest = "F-" + k
            else:
                dest = "extra-" + k
                lower(d, r, "F.bc", k)
                check(d, TASK[s], r, dest)
            assert r["input"] == ref["F-O3"]["input"]
            r["checkpoint"] = checkpoint(d, "diag", CPTS["frame"], "F", k)
            for n in PADS:
                g = r["pads"][str(n)]
                assert digest(d / dest / f"p{n}") == g["bin"]
                jobs.append([s, k, n, dest])
    os.sched_setaffinity(0, {4})
    rng = random.Random(2851)
    runs = []
    bench = time.time()
    for seed in TEST:
        rng.shuffle(jobs)
        for s, k, n, dest in jobs:
            p = W / s / dest
            ticks = sibling(4)
            t = time.perf_counter()
            out = sp.check_output(
                [f"./p{n}", "7", str(seed)], cwd=p, text=True, timeout=15
            )
            runs.append(
                dict(
                    s=s,
                    k=k,
                    n=n,
                    j=seed,
                    busy=sibling(4) - ticks,
                    wall=time.perf_counter() - t,
                    rows=[list(map(int, line.split())) for line in out.splitlines()],
                )
            )
    save(
        D / "paths.json.gz",
        dict(rows=rows, runs=runs, start=start, bench=bench, wall=time.time() - start),
    )


def report():
    d = read(D / "paths.json.gz")
    assert len(d["runs"]) == 4 * len(PADS) * len(TEST) * len(MODES)
    for s in list(TASK)[:-1]:
        archived = read(D / (s + ".json.gz"))
        for k in MODES:
            r = d["rows"][s + "/" + k]
            assert r["input"] == archived["F-O3"]["input"]
            assert r["bounded"] and r["extra"] and r["checkpoint"]["stats"]
            if k in ("O0", "O3"):
                assert r["pads"] == archived["F-" + k]["pads"]
    summary.SEEDS = TEST
    summary.busy = {}
    summary.values = {}
    for x in d["runs"]:
        key = x["s"], x["k"], x["n"], x["j"]
        summary.busy[key] = x["busy"]
        assert len(x["rows"]) == 28
        a = times(x["rows"])
        for i, t in enumerate([*a, st.geometric_mean(a)]):
            summary.values[(*key, i)] = t
    out = []
    for s in list(TASK)[:-1]:
        for k, l in [
            ("O0", "O3"),
            ("O0-opt", "O0"),
            ("O0-opt", "O3"),
            ("O3-fastRA", "O3"),
            ("O0-sel", "O0"),
        ]:
            ratio(out, "allocation", s, k, s, l, False)
    table("paths.csv", out)


if __name__ == "__main__":
    if "collect" in sys.argv:
        collect()
    report()
