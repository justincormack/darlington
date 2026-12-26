"""Public pilot only. Rebuild with pilot.py before invoking this file."""
import ctypes as c, os, random, shutil, statistics, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W = ROOT / ".lake/e33/machine"
sys.path.insert(0, str(ROOT / "experiments/28-compiler-decomposition/backend"))
import backend, context27, machine

def test_transition(key):
    subprocess.run(["cc", "-shared", key+".o", "-o", (key+".so")], cwd=W, check=True)
    f = c.CDLL(str(W / (key+".so"))).work
    u = c.c_uint64
    f.restype = u
    f.argtypes = [c.POINTER(u), u]
    rng = random.Random(334)
    for n in range(500):
        x = [rng.getrandbits(64) for _ in range(n)]
        assert f((u*n)(*x), n) == sum((a^b).bit_count() for a,b in zip(x,x[1:]))

def measure():
    os.sched_setaffinity(0, {4})
    test_transition("transition")
    test_transition("carry")
    context27.prep(W, "bitmap", "H", src=backend.source("avx"))
    records, jobs = {}, []
    for a in ("uninterrupted", "virtual", "swap"):
        shutil.copy(W / (a + ".o"), W / "kernel.o")
        records[a] = {}
        backend.check(W, "bitmap", records[a], a)
        jobs.extend((a, n) for n in backend.PADS)
    rng = random.Random(3304)
    raw = []
    for seed in (3359, 3361, 3371, 3373, 3389):
        rng.shuffle(jobs)
        for key, pad in jobs:
            start = time.time()
            busy = context27.sibling(4)
            rows = subprocess.check_output([W / key / f"p{pad}", "7", str(seed)], text=True)
            diff = context27.sibling(4) - busy
            values = [list(map(int, line.split())) for line in rows.splitlines()]
            assert len(values) == 28
            raw.append(dict(key=key, pad=pad, seed=seed, busy=diff, rows=values, start=start, wall=time.time()-start))
    mir = {k: machine.metrics((W / (k + ".mir")).read_text()) for k in ("virtual", "physical", "swap", "allocated")}
    backend.save(W / "public.json.gz", dict(records=records, raw=raw, mir=mir))
    return raw

def report(raw):
    med = statistics.median
    rows = {}
    for x in raw:
        rows.setdefault((x["key"], x["pad"]), {})[x["seed"]] = context27.times(x["rows"])
    print("Sibling busy ticks", sum(x["busy"] for x in raw), "max", max(x["busy"] for x in raw))
    for pad in backend.PADS:
        base = rows["uninterrupted", pad]
        for key in ("virtual", "swap"):
            print(key, pad)
            for k in range(4):
                ratios = [rows[key,pad][s][k] / base[s][k] for s in base]
                print(k, round(med(ratios), 4), sum(r <= 1.05 for r in ratios), "/5")

if __name__ == "__main__":
    report(measure() if "--run" in sys.argv else backend.read(HERE / "public.json.gz")["raw"])
