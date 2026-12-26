"""Rebuild each source/pipeline pair that originally produced a linked binary."""

from nominate import *
from reserve import identity


def candidates():
    items = {}
    for r in sessions():
        t = r["job"][0]
        for j, x in enumerate(r["attempts"]):
            if "binary" not in x:
                continue
            k = identity(t, x)
            if k not in items:
                items[k] = (t, x)
            else:
                y = items[k][1]
                assert all(
                    x[name] == y[name]
                    for name in ("passes", "src", "source", "obj", "binary")
                )
    return items


def sweep(cpu, jobs):
    os.sched_setaffinity(0, {cpu})
    paths = {t: WORK / f"replay-{t}-{cpu}" for t in tasks}
    for t, d in paths.items():
        prep(d, t)
    out = {}
    for k, (t, x) in jobs:
        d = paths[t]
        a = time.monotonic()
        (d / ("edit.ll" if x["source"] == "ll" else "kernel.rs")).write_text(x["src"])
        cmd = compile_ir(d, x["source"], x["passes"])
        link(d)
        verify = []
        for f, field in [("kernel.o", "obj"), ("program", "binary")]:
            digest = sha((d / f).read_bytes())
            assert digest == x[field], (k, field)
            verify.append(digest)
        out[k] = dict(
            obj=verify[0],
            binary=verify[1],
            cpu=cpu,
            elapsed=time.monotonic() - a,
            bc=sha((d / "final.bc").read_bytes()),
        )
    return out


if __name__ == "__main__":
    t = time.time()
    jobs = sorted(candidates().items())
    print("replay", len(jobs), flush=True)
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    with cf.ThreadPoolExecutor(2) as pool:
        lhs, rhs = pool.map(lambda c: sweep(c, jobs[c - 6 :: 2]), [6, 7])
    v = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(
        DATA / "replay.json.gz",
        dict(
            records={**lhs, **rhs},
            start=t,
            end=time.time(),
            cpu=v.ru_utime + v.ru_stime - u.ru_utime - u.ru_stime,
        ),
    )
    print("elapsed", time.time() - t)
