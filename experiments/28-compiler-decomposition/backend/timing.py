"""Single-core comparison by exact linked binary. Never time an edited MIR restart as a clean control."""

from machine import *


def entries():
    doc = read(D / "machine.json.gz")
    for s, task in TASK.items():
        base = read(D / (s + ".json.gz"))
        for k, r in base.items():
            if "failure" not in r:
                yield s, k, r
        if s in doc:
            for k, r in doc[s]["variants"].items():
                if "failure" not in r:
                    yield s, k, r


def register():
    jobs = {}
    for s, k, r in entries():
        d = W / s / r.get("reuse", k)
        for n in PADS:
            p = d / f"p{n}"
            g = r["pads"][str(n)]
            assert g["bin"] == digest(p)
            key = f"{TASK[s]}-{n}-{g['bin']}"
            v = jobs.setdefault(
                key,
                dict(
                    src=s,
                    task=TASK[s],
                    path=str(p.relative_to(W)),
                    n=n,
                    bin=g["bin"],
                    uses=[],
                ),
            )
            v["uses"].append([s, k])
    env = {
        cmd[0].split("/")[-1]: sp.check_output(cmd, text=True).splitlines()[:5]
        for cmd in [
            ["rustc", "-vV"],
            [str(compiler_bin() / "opt"), "--version"],
            [str(compiler_bin() / "llc"), "--version"],
            ["cc", "--version"],
            ["ld", "--version"],
            ["objdump", "--version"],
            ["uname", "-srmo"],
        ]
    }
    save(
        D / "manifest.json.gz",
        dict(
            jobs=jobs,
            seeds=SEEDS,
            env=env,
            driver=digest(P / "driver.c"),
            abi=digest(P / "abi.s"),
        ),
    )
    print(len(jobs), sum(len(r["uses"]) for r in jobs.values()))


def measure():
    from context27 import sibling

    os.sched_setaffinity(0, {4})
    doc = read(D / "manifest.json.gz")
    jobs = doc["jobs"]
    keys = sorted(jobs)
    rng = random.Random(2805)
    start = time.time()
    rec = dict(start=start, order=[], runs={}, cpu=4)
    cost = cpu()
    for seed in SEEDS:
        rng.shuffle(keys)
        for id in keys:
            v = jobs[id]
            p = W / v["path"]
            assert digest(p) == v["bin"]
            t = time.perf_counter()
            u = cpu()
            ticks = sibling(4)
            p = sp.run(
                ["./" + p.name, "7", str(seed)],
                cwd=p.parent,
                capture_output=True,
                text=True,
                timeout=15,
            )
            row = dict(
                wall=time.perf_counter() - t,
                cpu=cpu() - u,
                busy=sibling(4) - ticks,
                seed=seed,
                rc=p.returncode,
            )
            rec["order"].append([seed, id])
            if not p.returncode:
                row["rows"] = [list(map(int, l.split())) for l in p.stdout.splitlines()]
                assert len(row["rows"]) == 28
            else:
                row["error"] = p.stderr
            rec["runs"].setdefault(id, []).append(row)
        print("seed", seed, "wall", round(time.time() - start, 1), flush=True)
    rec.update(wall=time.time() - start, childCPU=cpu() - cost)
    save(D / "samples.json.gz", rec)


if __name__ == "__main__":
    native()
    if sys.argv[1] == "register":
        register()
    if sys.argv[1] == "measure":
        measure()
