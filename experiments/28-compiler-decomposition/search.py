"""Measure the development grid and bounded, ordered reductions."""

from native import *
from policy import *
from multiprocessing import Process

os.environ["LC_ALL"] = "C"
DEV = [k for k in DEV if k not in read(D / "excluded.json")]


def pool(fn, jobs):
    def go(cpu):
        os.sched_setaffinity(0, {cpu})
        for args in jobs[cpu::4]:
            fn(*args)

    ps = [Process(target=go, args=(i,)) for i in range(4)]
    for p in ps:
        p.start()
    for p in ps:
        p.join()
    assert all(p.exitcode == 0 for p in ps)


def idp(p):
    return sha(p)[:16]


def loc(k, p, pad=0):
    return root(k) / f"{idp(p)}-{pad}"


def build(k, p, pad=0):
    d = loc(k, p, pad)
    file = d / "build.json.gz"
    if file.exists():
        return read(file)
    d.mkdir(parents=True, exist_ok=True)
    start = time.time()
    try:
        if not pad:
            r = compile_to(k, d, p)
        else:
            base = build(k, p, 0)
            if "error" in base:
                raise ValueError(base["error"])
            shutil.copy(loc(k, p) / "kernel.o", d / "kernel.o")
            r = dict(cmd=[], obj=digest(d / "kernel.o"))
        r["graph"] = link(k, d, pad, r["cmd"])
    except (ValueError, sp.TimeoutExpired, AssertionError, KeyError) as exc:
        r = dict(error=repr(exc))
        print("failed", k, idp(p), r["error"][:110], flush=True)
    r.update(policy=p, case=k, pad=pad, wall=time.time() - start)
    write(file, r)
    return r


def admit(k):
    f = root(k) / "admit.json"
    if f.exists():
        return read(f)
    prepare(k)
    check = {"original": "ordinary"}
    lang = CASES[k]["lang"]
    if lang == "rs":
        check["B"] = "rustB"
    if lang != "s":
        assert expansion(k) == FULL
        check.update(standard="default<O3>", full=FULL)
    builds = {n: build(k, p) for n, p in check.items()}
    ids = {n: b.get("graph", {}).get("binary") for n, b in builds.items()}
    ok = (
        bool(ids["original"])
        if lang == "s"
        else bool(ids["full"] and ids["full"] == ids["standard"])
    )
    r = dict(k=k, ok=ok, binaries=ids)
    print("admit", k, ok, {n: (v or "-")[:6] for n, v in ids.items()}, flush=True)
    write(f, r)
    return r


def measure(k, pols, seeds, rounds, label, pad=0, shift=False):
    assert admit(k)["ok"] or label.startswith(("reserve-", "shift-"))
    cache = {}
    eligible = {}
    for p in pols:
        b = build(k, p, pad)
        if "error" in b:
            continue
        h = b["graph"]["binary"]
        eligible[p] = h
        cache.setdefault(h, p)
    rows = {}
    for seed in seeds:
        ids = list(cache)
        random.Random(int(sha(k + label)[:8], 16) + seed + pad).shuffle(ids)
        for h in ids:
            f = root(k) / "samples" / f"{label}-{h}-{seed}.json.gz"
            if f.exists():
                r = read(f)
            else:
                try:
                    r = sample(k, loc(k, cache[h], pad), seed, rounds, shift)
                except (ValueError, sp.TimeoutExpired) as e:
                    r = dict(error=repr(e))
                r.update(
                    binary=h,
                    pad=pad,
                    core=min(os.sched_getaffinity(0)),
                    label=label,
                    case=k,
                )
                write(f, r)
            rows.setdefault(h, []).append(r)
    return {p: rows[h] for p, h in eligible.items() if all("ns" in x for x in rows[h])}


def ratios(ys, xs):
    return [
        st.median(a["ns"][i] / b["ns"][i] for a, b in zip(ys, xs))
        for i in range(len(xs[0]["ns"]))
    ]


def dev(k, pols, confirm=False):
    if confirm:
        results = measure(k, pols, [449, 457, 463], 7, "confirm")
    else:
        results = measure(k, pols, [421, 431], 5, "search")
    assert FULL in results
    return {idp(p): ratios(rows, results[FULL]) for p, rows in results.items()}


def grid(k):
    if not admit(k)["ok"]:
        return
    r = dev(k, list(GRID.values()))
    write(root(k) / "grid.json", r)
    print("grid", k, len(r), flush=True)


def minimize(k):
    trials = []
    for direct in [True, False]:
        drop = set()
        order = GROUPS if direct else GROUPS[::-1]

        def step(key, indices):
            pol = without(drop | indices)
            v = dev(k, [FULL, pol]).get(idp(pol))
            keep = bool(v and max(v) <= 1.05)
            trials.append(
                dict(
                    case=k,
                    forward=direct,
                    key=key,
                    deleted=sorted(drop | indices),
                    policy=pol,
                    ratios=v,
                    accepted=keep,
                )
            )
            if keep:
                drop.update(indices)

        for group in order:
            step(group, remove(group))
        left = sorted(remove(*GROUPS) - drop, reverse=direct)
        for i in left[:4]:
            step(str(i), {i})
    write(root(k) / "trials.json.gz", trials)


def sweep(k, pols, confirm=False):
    r = dev(k, pols, confirm)
    write(root(k) / ("confirm.json" if confirm else "sweep.json"), r)
    print("confirm" if confirm else "sweep", k, len(r), flush=True)


DONORS = ["b0", "c0", "g0", "h0"]


def groups():
    return {
        **{k: [k] for k in DEV},
        **{
            f: [k for k in DEV if CASES[k]["family"] == f]
            for f in ["scan", "filter", "banks", "hash"]
        },
        "all": DEV,
    }


def choose(pols, confirm=False):
    scores = {
        k: read(root(k) / ("confirm.json" if confirm else "sweep.json")) for k in DEV
    }
    winners = {}
    for scope, keys in groups().items():
        pool = []
        for name, p in pols.items():
            loss = max(max(scores[k].get(idp(p), [999])) for k in keys)
            if loss <= 1.05 and (p == FULL or count(p) < count(FULL)):
                pool.append((count(p), loss, name))
        winners[scope] = sorted(pool)
    return winners


def run():
    # Keep dependencies of hand-IR inputs in the first wave.
    pool(admit, [(k,) for k in DONORS])
    pool(grid, [(k,) for k in DEV])
    assert all((root(k) / "grid.json").exists() for k in DEV)
    pool(minimize, [(k,) for k in DONORS])
    orders = [read(root(k) / "trials.json.gz") for k in DONORS]
    write(D / "deletions.json.gz", orders)
    policies = dict(GRID)
    for direction in [True, False]:
        for rows in orders:
            ok = [x for x in rows if x["forward"] == direction and x["accepted"]]
            for x in ok[::-1][:3]:
                p = x["policy"]
                if p not in policies.values():
                    policies["reduce-" + idp(p)[:8]] = p
    write(D / "candidates.json.gz", policies)
    pool(sweep, [(k, list(policies.values())) for k in DEV])
    shortlist = choose(policies)
    finalists = {
        s: [u[-1] for u in vs if u[-1] != "full"][:2] + ["full"]
        for s, vs in shortlist.items()
    }
    write(D / "shortlist.json", shortlist)
    jobs = []
    for k in DEV:
        names = sorted(
            {n for s, keys in groups().items() if k in keys for n in finalists[s]}
        )
        jobs.append((k, [policies[n] for n in names], True))
    pool(sweep, jobs)
    final = choose(policies, True)
    picks = {
        s: next(v[2] for v in vs if v[2] in finalists[s]) for s, vs in final.items()
    }
    write(D / "decisions.json", dict(picks=picks, confirm=final, finalists=finalists))
    print(picks, flush=True)


def initial(k):
    if admit(k)["ok"]:
        for p in read(D / "initial-grid.json").values():
            build(k, p)


if __name__ == "__main__":
    if "initial" in sys.argv:
        pool(admit, [(k,) for k in DONORS])
        pool(initial, [(k,) for k, r in CASES.items() if r["split"] == "dev"])
    else:
        run()
