"""Primary measurement. Every case is fixed in advance. No reselection."""

from fixed import *

SEEDS = [1601, 1607, 1609, 1613, 1619, 1621, 1627, 1637, 1657]
PADS = [0, 32]
M = read(D / "manifest.json")


def sibling():
    ticks = list(map(int, Path("/proc/stat").read_text().splitlines()[13].split()[1:9]))
    return sum(ticks) - sum(ticks[3:5])


def collect():
    os.sched_setaffinity(0, {4})
    out = []
    checks = read(D / "checks.json.gz")
    for k, b in M["cases"].items():
        assert digest(W / k / "program") == b["binary"] == checks[k]["obj"]["binary"]
    for seed in SEEDS:
        order = sorted(M["cases"])
        random.Random(seed + 29).shuffle(order)
        for key in order:
            start = time.monotonic()
            b = sibling()
            p = sp.run(
                ["./program", "15", str(seed)],
                cwd=W / key,
                text=True,
                capture_output=True,
                check=True,
                timeout=20,
            )
            out.append(
                dict(
                    key=key,
                    binary=M["cases"][key]["binary"],
                    seed=seed,
                    wall=time.monotonic() - start,
                    busy=sibling() - b,
                    rows=[
                        list(map(int, line.split())) for line in p.stdout.splitlines()
                    ],
                )
            )
    write(D / "times.json.gz", out)


def score():
    raw = read(D / "times.json.gz")
    data = {}
    for r in raw:
        assert r["binary"] == M["cases"][r["key"]]["binary"]
        tag = (r["key"], r["seed"])
        assert tag not in data and len(r["rows"]) == 60
        xs = []
        for c in range(4):
            times = [ns / n for i, _, ns, n in r["rows"] if i == c]
            assert len(times) == 15
            xs.append(st.median(times))
        data[tag] = (xs, r["busy"])
    assert len(data) == len(SEEDS) * len(M["cases"])

    def get(k, p, s):
        return data[f"{k}-{p}", s]

    for k in M["sources"]:
        ref = "evenRef" if k in ("even", "evenRef") else "c0"
        for base in [ref] + (["packed"] if k in ("even", "strict", "dword") else []):
            for c in range(4):
                for pad in PADS:

                    def pairs():
                        for seed in SEEDS:
                            x, xb = get(k, pad, seed)
                            y, yb = get(base, pad, seed)
                            yield x[c], y[c], xb + yb

                    v = list(pairs())
                    ratios = [x / y for x, y, b in v]
                    quiet = [x / y for x, y, b in v if not b]
                    yield dict(
                        worker=k,
                        base=base,
                        regime=c,
                        pad=pad,
                        ns=st.median(t[0] for t in v),
                        ratio=round(st.median(ratios), 6),
                        low=round(min(ratios), 6),
                        high=round(max(ratios), 6),
                        faster=sum(x < 1 / 1.05 for x in ratios),
                        slower=sum(x > 1.05 for x in ratios),
                        quiet_n=len(quiet),
                        quiet=round(st.median(quiet), 6) if quiet else "",
                    )


def summary(scores):
    checks = read(D / "checks.json.gz")
    for k, ref in sorted(set((v["worker"], v["base"]) for v in scores)):
        vs = [v for v in scores if v["worker"] == k and v["base"] == ref]
        pos = [checks[f"{k}-{p}"]["obj"]["entry"] % 64 for p in PADS]
        assert pos[0] != pos[1]

        def change(c):
            q = [r for r in vs if r["regime"] == c]
            return (
                "faster"
                if min(x["faster"] for x in q) >= 7
                else "slower"
                if min(x["slower"] for x in q) >= 7
                else "unclear"
            )

        def worst(pad):
            return max(v["ratio"] for v in vs if v["pad"] == pad)

        w = max(map(worst, PADS))
        yield dict(
            worker=k,
            base=ref,
            bytes=len(bytes.fromhex(checks[k + "-0"]["obj"]["code"])),
            mod0=pos[0],
            mod32=pos[1],
            absolute_ns=round(st.geometric_mean(v["ns"] for v in vs), 2),
            gm=round(st.geometric_mean(v["ratio"] for v in vs), 5),
            worst=w,
            pad0=worst(0),
            pad32=worst(32),
            quiet_worst=max(v["quiet"] for v in vs)
            if all(v["quiet"] for v in vs)
            else "",
            competitive=int(w <= 1.05) if ref != "packed" else "",
            **{f"class{c}": change(c) for c in range(4)},
        )


if __name__ == "__main__":
    if "collect" in sys.argv:
        collect()
    scores = list(score())
    table(D / "classes.csv", scores)
    table(D / "summary.csv", summary(scores))
