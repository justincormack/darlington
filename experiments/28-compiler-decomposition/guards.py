"""Independent resource and boundary checks on each distinct 27 worker object."""

from hold import *


def objects():
    for k, r in CASES.items():
        if not vec(r["task"]):
            continue
        for key, b in read(D / "builds" / (k + ".json.gz")).items():
            if "error" not in b:
                yield b["obj"], r["task"], root(k) / key
        if (D / "traces" / (k + ".json.gz")).exists():
            z = read(D / "traces" / (k + ".json.gz"))
            for side in ["Before", "After"]:
                yield z[side]["object"], r["task"], W / "traces" / k / side
    for f in sorted((D / "follow").glob("*.gz")):
        z = read(f)
        s = z["source"]
        if vec(s["task"]):
            for r in z["placements"]["16"].values():
                b = r["compiled"]
                yield b["obj"], s["task"], loc(s["key"], b["policy"])


def check(h, t, src):
    from backend.backend import stack
    from hidden27 import extra

    d = W / "guards" / h
    d.mkdir(exist_ok=True, parents=True)
    start = time.time()
    shutil.copy(src / "kernel.o", d)
    shutil.copy(root(t[0] + "0") / "abi.o", d)
    assert digest(d / "kernel.o") == h
    r = dict(obj=h, task=t)
    try:
        r["externals"] = cmd(d, ["nm", "-u", "kernel.o"])
        assert all(
            x.split()[-1] in ("_GLOBAL_OFFSET_TABLE_", "memcpy", "memmove", "memset")
            for x in r["externals"].splitlines()
        ), r["externals"]
        stack(d, t, r)
        r["edges"] = extra(d, t, False)
    except (ValueError, AssertionError, sp.TimeoutExpired) as e:
        r["error"] = repr(e)
    r["wall"] = time.time() - start
    write(d / "guard.json", r)


if __name__ == "__main__":
    jobs = {h: (t, s) for h, t, s in objects()}
    if "collect" in sys.argv:
        pool(check, [(h, *z) for h, z in jobs.items()])
        write(
            D / "guards.json.gz",
            {h: read(W / "guards" / h / "guard.json") for h in jobs},
        )
    checks = read(D / "guards.json.gz")
    assert set(checks) == set(jobs)
    errors = [v.get("error") for v in checks.values() if "error" in v]
    print(
        len(jobs),
        "objects",
        sum(v["wall"] for v in checks.values()),
        len(errors),
        "failures",
        errors[:4],
    )
    failed = {h for h, r in checks.items() if "error" in r}
    expected = {
        read(D / "builds" / (k + ".json.gz"))[idp(POL["add-ipa"]) + "-0"]["obj"]
        for k in ("b2", "b3")
    }
    assert failed == expected and all("./bound -11" in e for e in errors)
    for k in ("b2", "b3"):
        for name in ("plain", "sroa", "rest", "cleanup"):
            f = D / "stack" / (k + "-" + name + ".json.gz")
            if f.exists():
                r = read(f)
                assert r["obj"] == r["guard"]["obj"]
                print(k, name, r["allocas"], r["guard"].get("error", "pass"))
