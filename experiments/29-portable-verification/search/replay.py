"""Replay every distinct Rust submission with ordinary rustc, independent of nomination."""

from reserve import *


def inputs():
    allr = list(sessions()) + [r for r, v, z in extension()]
    jobs = {}
    for r in allr:
        t = "compact" if r["key"].startswith("extend") else r["job"][0]
        for i, z in enumerate(r["attempts"]):
            if z["kind"] != "rs":
                continue
            key = sha(z["src"])
            x = jobs.setdefault(key, dict(t=t, src=z["src"], labels=[]))
            x["labels"].append(r["key"] + "/" + str(i))
            if z["seq"] == FULL:
                for field in ["obj", "binary"]:
                    if field in z:
                        assert x.setdefault(field, z[field]) == z[field]
    return jobs


def check_batch(job):
    cpu0, items = job
    os.sched_setaffinity(0, {cpu0})
    jobs = {}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        for t in tasks:
            d = Path(tmp) / t
            d.mkdir()
            gate(d, t)
            for key, z in items:
                if z["t"] != t:
                    continue
                now, c = time.monotonic(), cpu()
                result = dict(labels=z["labels"], ok=False)
                try:
                    (d / "kernel.rs").write_text(z["src"])
                    compile_worker(d, "rs", FULL, z["src"], "A")
                    link(d)
                    result.update(
                        obj=digest(d, "kernel.o"), binary=digest(d, "program")
                    )
                    for field in ["obj", "binary"]:
                        if field in z:
                            assert z[field] == result[field]
                    validate(d, SEEDS[0])
                    w = run(d, "./program", "witness", str(SEEDS[0]))
                    assert sha(w) == starter(t)["witness"]
                    result.update(ok=True, witness=sha(w))
                except (ValueError, subprocess.TimeoutExpired) as e:
                    result["error"] = str(e)
                result.update(cpu=cpu() - c, wall=time.monotonic() - now)
                jobs[key] = result
    return jobs


def replay():
    jobs = inputs()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    st, c = time.time(), cpu()
    with pool.ProcessPoolExecutor(3) as ex:
        blocks = ex.map(
            check_batch,
            [(cpu0, list(jobs.items())[i::3]) for i, cpu0 in enumerate(cpus)],
        )
    records0 = {k: z for d in blocks for k, z in d.items()}
    write(
        DATA / "ordinary.json.gz",
        dict(rows=records0, start=st, cpu=cpu() - c, wall=time.time() - st),
    )


if __name__ == "__main__":
    if "run" in sys.argv:
        replay()
    data = read(DATA / "ordinary.json.gz")
    assert set(data["rows"]) == set(inputs())
    for k, z in inputs().items():
        s = data["rows"][k]
        assert s["labels"] == z["labels"]
        for field in ["obj", "binary"]:
            if field in z:
                assert s[field] == z[field]
    print(
        "ordinary replay",
        len(data["rows"]),
        "failed",
        sum(not r["ok"] for r in data["rows"].values()),
        "wall",
        data["wall"],
    )
