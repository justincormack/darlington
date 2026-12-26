"""Independent gate, stored IR and paired measurements. No feedback to nomination."""

from nominate import *
from recovery28 import recipes

# Reuse the linked graph walker on the same caller/ABI. Reset after its module import.
from fingerprint27 import fingerprint

os.sched_setaffinity(0, {6, 7})
os.environ["W"] = str(WORK)
SEEDS = (461, 479, 487)
PADS = (0, 32)
REGIMES = ("original", "shifted")


def sibling(cpu):
    v = list(
        map(int, Path("/proc/stat").read_text().splitlines()[cpu + 9].split()[1:9])
    )
    return sum(v) - sum(v[3:5])


def identity(t, p):
    return (
        t
        + "-"
        + sha(
            json.dumps(
                [p["source"], p["src"], p["passes"], p.get("ordinary", "")]
            ).encode()
        )[:20]
    )


def _plan():
    nominations = read(DATA / "nominations.json")
    cases = {}
    keys = {}

    def add(t, name, candidate):
        idx = identity(t, candidate)
        keys[name] = idx
        rr = cases.setdefault(
            idx,
            dict(
                t=t,
                src=candidate["src"],
                source=candidate["source"],
                passes=candidate["passes"],
                ordinary=candidate.get("ordinary", ""),
            ),
        )
        if "binary" in candidate:
            for k in ["obj", "binary"]:
                assert rr.setdefault(k, candidate[k]) == candidate[k]

    for t in tasks:
        for tag, candidate in recipes(t):
            add(t, t + "/" + tag, candidate)
    for r in sessions():
        t, a, b, cpu = r["job"]
        for c in nominations[r["key"]]:
            label = r["key"] + "/" + str(c["limit"])
            v = code(r, c["pick"])
            add(t, label, v)
            for n, seq in [("full", full), ("lean", base)]:
                add(
                    t,
                    label + "/" + n,
                    dict(source=v["source"], src=v["src"], passes=seq),
                )
    # Supplementary attribution only. This cannot affect live choices.
    for t in tasks:
        for block in range(1, 4):
            label = f"{t}-C{block}/80"
            candidate = cases[keys[label]]
            seq = candidate["passes"]
            if seq == base:
                continue
            drop = "cgscc(inline)" if t == "compact" else "loop-vectorize"
            if drop in seq:
                shorter = (
                    seq.replace(drop + ",", "", 1)
                    if drop + "," in seq
                    else seq.replace("," + drop, "", 1)
                )
                if shorter != seq:
                    add(
                        t,
                        label + "/without",
                        dict(
                            src=candidate["src"],
                            source=candidate["source"],
                            passes=shorter,
                        ),
                    )
            for arm, other in [
                ("starter", t + "/lean"),
                ("A", f"{t}-A{block}/80"),
                ("B", f"{t}-B{block}/80"),
            ]:
                source = cases[keys[other]]
                add(
                    t,
                    label + "/" + arm,
                    dict(src=source["src"], source=source["source"], passes=seq),
                )
    return dict(keys=keys, cases=cases)


def before(d, t, regime):
    if regime == "original":
        return
    p = d / "driver.c"
    code = (
        p.read_text()
        .replace("32768+(seed%31)", "16384+(seed%31)")
        .replace("2048+(seed%31),1024+(seed%7)", "1024+(seed%31),256+(seed%7)")
    )
    assert code != p.read_text()
    p.write_text(code)
    run(
        d,
        "cc",
        "-O3",
        "-march=x86-64-v3",
        "-D" + t.upper(),
        "-c",
        "driver.c",
        "-o",
        "driver.o",
    )


def build_case(item):
    (idx, v), cpu = item
    os.sched_setaffinity(0, {cpu})
    dst = WORK / "measure" / idx
    d = WORK / "cases" / idx
    st = time.monotonic()
    prep(d, v["t"])
    (d / ("edit.ll" if v["source"] == "ll" else "kernel.rs")).write_text(v["src"])
    r = dict(status="failed", artifacts={}, start=time.time(), cpu=cpu)
    try:
        a = time.monotonic()
        r["cmd"] = compile_ir(d, v["source"], v["passes"], v["ordinary"])
        r["compile"] = time.monotonic() - a
        r["obj"] = sha((d / "kernel.o").read_bytes())
        if "obj" in v:
            assert r["obj"] == v["obj"]
        r["asm"] = (d / "disassembly.txt").read_text()
        if v["ordinary"] != "native":
            r["ir"] = (d / "final.ll").read_text()
            r["bc"] = sha((d / "final.bc").read_bytes())
        if v["ordinary"] == "bc":
            # Freeze compiler output and replay the literal bytes again.
            saved = (d / "final.bc").read_bytes()
            (d / "stored.bc").write_bytes(saved)
            llc = ["stored.bc" if k == "final.bc" else k for k in r["cmd"][-1]]
            a = time.monotonic()
            run(d, *llc)
            r["replay_elapsed"] = time.monotonic() - a
            assert sha((d / "kernel.o").read_bytes()) == r["obj"]
        for regime in REGIMES:
            before(d, v["t"], regime)
            for n in PADS:
                a = time.monotonic()
                link(d, n)
                elapsed = time.monotonic() - a
                g = fingerprint(d)
                g["link"] = elapsed
                g["driver"] = sha((d / "driver.o").read_bytes())
                if n == 0 and regime == "original" and "binary" in v:
                    assert g["bin"] == v["binary"]
                for i in SEEDS:
                    validate(d, i)
                path = dst / g["bin"]
                path.mkdir(parents=True, exist_ok=True)
                shutil.copy(d / "program", path / "program")
                r["artifacts"][f"{regime}-{n}"] = g
        r["status"] = "ok"
    except (ValueError, subprocess.TimeoutExpired) as e:
        print("failure", idx, str(e)[:140], flush=True)
        r["error"] = str(e)
    r["elapsed"] = time.monotonic() - st
    return idx, r


def measure(t, cpu, results):
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(28287)
    where = {}
    for k, r in results.items():
        if not k.startswith(t + "-") or r["status"] != "ok":
            continue
        for tag, z in r["artifacts"].items():
            where.setdefault((tag, z["bin"]), k)
    rows = []
    for seed in SEEDS:
        order = sorted(where.items())
        rng.shuffle(order)
        for (tag, h), k in order:
            d = WORK / "measure" / k / h
            assert sha((d / "program").read_bytes()) == h
            b = sibling(cpu)
            start = time.time()
            raw = sample(d, seed, 11)
            rows.append(
                dict(
                    t=t,
                    seed=seed,
                    cpu=cpu,
                    tag=tag,
                    h=h,
                    start=start,
                    elapsed=time.time() - start,
                    busy=sibling(cpu) - b,
                    raw=raw,
                    ns=times(raw),
                )
            )
    return rows


def execute():
    p = _plan()
    t0 = time.time()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    start = resource.getrusage(resource.RUSAGE_CHILDREN)
    jobs = list(p["cases"].items())
    print(len(jobs), "cases", flush=True)

    def tasks_for(c):
        return [build_case((job, c)) for job in jobs[c - 6 :: 2]]

    with cf.ThreadPoolExecutor(2) as pool:
        blocks = list(pool.map(tasks_for, [6, 7]))
    results = dict(blocks[0] + blocks[1])
    tc = time.time()
    print("compiled", tc - t0, flush=True)
    with cf.ThreadPoolExecutor(2) as pool:
        a, b = pool.map(lambda x: measure(*x, results), zip(tasks, [6, 7]))
    print(len(a) + len(b), "timing runs", time.time() - tc)
    end = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(
        DATA / "reserve.json.gz",
        dict(
            **p,
            results=results,
            measurements=a + b,
            start=t0,
            compiled=tc,
            end=time.time(),
            cpu=end.ru_utime + end.ru_stime - start.ru_utime - start.ru_stime,
        ),
    )


if __name__ == "__main__":
    execute()
