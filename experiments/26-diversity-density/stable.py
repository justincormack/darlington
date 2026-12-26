"""Post-study single-core confirmation with matched load and multiple placements."""

from pairs import *
from nominate import measure


def check():
    cpu = 0
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(2648)
    vals = []
    rows = records(DATA / "delivery.csv")
    for t in TASKS:
        keys = {
            r["id"]
            for r in rows
            if r["task"] == t
            and r["horizon"] == "170"
            and r["arm"] in ["A", "X", "H", "open", "local", "portfolio", "auto"]
        }
        keys.update(
            r[c]
            for r in records(DATA / "matched.csv")
            if r["task"] == t
            and r["route"] == "agent"
            and r["family"] in ["direct", "hash", "fused", "banks"]
            and r["horizon"] == "80"
            for c in ["start", "id"]
        )
        configs = []
        for n in [0, 16, 48]:
            p = read(DATA / f"pair-{t}-{n}.json.gz")
            for k in sorted(keys):
                build = p["builds"][k] if n else outcome(k)["build"]
                d = (
                    WORK / "placements" / str(n) / k
                    if n
                    else WORK / "built" / (k + "-3")
                )
                assert sha((d / "bench").read_bytes()) == build["binary"]
                assert build["graph"]["hash"] == outcome(k)["build"]["graph"]["hash"]
                configs.append((n, k, d))
        for i in RES:
            rng.shuffle(configs)
            for n, k, d in configs:
                v = lab.run(d, cpu, i, 11, order=5)
                vals.append(dict(id=k, pad=n, core=cpu, seed=i, score=measure(v), **v))
    write(DATA / "stable.json.gz", vals)


if __name__ == "__main__":
    check()
