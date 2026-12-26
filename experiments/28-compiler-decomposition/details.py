"""Summarise development, transfer, timing sensitivity and collection costs."""

from summarise import *


def development():
    for k in DEV:
        ratios = routes[k]["sweep"]
        for a, p in read(D / "candidates.json.gz").items():
            q = ratios[idp(p)]
            yield dict(
                case=k,
                arm=a,
                policy=idp(p),
                resource_ok=int(compliant(k, p)),
                written=count(p),
                mix=norm(geo(q)),
                worst=norm(max(q)),
                **{f"class{i}": norm(x) for i, x in enumerate(q)},
            )


def factorial():
    for k in DEV:
        for mode, names in [
            ("add", ["min", "add-loop", "add-vec", "add-both"]),
            ("remove", ["no-both", "no-vec", "no-loop", "full"]),
        ]:
            grid = routes[k]["sweep"]
            vals = [grid[idp(GRID[n])] for n in names]
            for c in [-1, 0, 1, 2, 3]:
                a, b, d, e = [geo(q) if c < 0 else q[c] for q in vals]
                yield dict(
                    case=k,
                    mode=mode,
                    regime="mix" if c < 0 else c,
                    neither=norm(a),
                    loop=norm(b),
                    vector=norm(d),
                    both=norm(e),
                    interaction=norm(a * e / b / d),
                )


def transfer():
    for k, r in routes.items():
        if not r["admit"]["ok"] or k.endswith("asm"):
            continue
        t = r["tested"]
        for arm, p in t["assignment"].items():
            if arm not in ("family", "corpus", "self", "donor", "inline-after"):
                continue
            for shift in [False, True]:
                if arm == "inline-after" and shift:
                    continue
                clean = []
                same = True
                for pad in PADS:
                    lab = ("shift-" if shift else "reserve-") + str(pad)
                    ids = t["cond"][lab]
                    same &= ids[arm] == ids["full"]
                    usable = [
                        i
                        for i, s in enumerate(SEEDS)
                        if all(
                            observed[k, lab, ids[n], s + 1000 * shift]["busy"] == 0
                            for n in (arm, "full")
                        )
                    ]
                    if usable:
                        for c in range(1 if shift else 4):
                            z = relative(k, arm, c, pad, shift)
                            clean.append(st.median(z[i] for i in usable))
                v = worst(k, arm, shift)
                yield dict(
                    case=k,
                    split=CASES[k]["split"],
                    arm=arm,
                    shift=int(shift),
                    policy=p,
                    written=count(POL[p]),
                    identical=int(same),
                    worst=norm(v),
                    qualifies=int(v <= 1.05),
                    quiet_worst=norm(max(clean))
                    if len(clean) == (2 if shift else 8)
                    else "",
                )


def sensitivity():
    for a, b in PAIRS:
        vals = []
        for pad in PADS:
            lab = "reserve-" + str(pad)
            ys = relative(b, "min", -1, pad)
            xs = relative(a, "min", -1, pad)
            quiet = [
                y / x
                for seed, x, y in zip(SEEDS, xs, ys)
                if not any(
                    observed[k, lab, routes[k]["tested"]["cond"][lab][n], seed]["busy"]
                    for k in (a, b)
                    for n in ("full", "min")
                )
            ]
            yield dict(
                original=a,
                explicit=b,
                pad=pad,
                all=norm(st.median(y / x for x, y in zip(xs, ys))),
                quiet_n=len(quiet),
                quiet=norm(st.median(quiet)) if quiet else "",
            )


def costs():
    work = defaultdict(list)
    for k, r in routes.items():
        bs = read(D / "builds" / (k + ".json.gz"))
        for x in r["prep"]["cmd"]:
            work[
                "setup-" + ("object" if "original.o" in x["argv"] else "other")
            ].append(x)
        for b in bs.values():
            if "error" in b:
                work["failed-build"].append(b)
                continue
            for x in b["cmd"]:
                n = Path(x["argv"][0]).name
                if n == "opt" and "-passes=verify" in x["argv"]:
                    n = "verify"
                work[
                    n
                    if n in ("opt", "verify", "llc", "program", "bench", "probe")
                    else "link/assemble"
                ].append(x)
    for x in raw:
        work[x["label"].split("-")[0]].append(x)
    for f in sorted((D / "traces").glob("*.gz")):
        r = read(f)
        work["trace"].extend(r["cmd"])
        for arm in ("Before", "After"):
            work["trace"].extend(r[arm].get("samples", []))
    for n, ls in sorted(work.items()):
        yield dict(
            category=n,
            commands=len(ls),
            wall_s=round(sum(x["wall"] for x in ls), 3),
            cpu_s=round(sum(x["cpu"] for x in ls), 3) if "cpu" in ls[0] else "",
            sibling_active=sum(x.get("busy", 0) > 0 for x in ls),
        )


def admission():
    for k, r in routes.items():
        bs = read(D / "builds" / (k + ".json.gz"))

        def item(a):
            b = bs[idp(POL[a]) + "-0"]
            assert b["graph"]["binary"] == r["admit"]["binaries"][a]
            return b

        if CASES[k]["lang"] == "s":
            continue
        f = item("full")
        for a in r["admit"]["binaries"]:
            b = item(a)
            yield dict(
                case=k,
                arm=a,
                admitted=int(r["admit"]["ok"]),
                size=b["graph"]["size"],
                object_equal=int(b["obj"] == f["obj"]),
                graph_equal=int(b["graph"]["hash"] == f["graph"]["hash"]),
                linked_equal=int(b["graph"]["binary"] == f["graph"]["binary"]),
            )


if __name__ == "__main__":
    for f in [development, factorial, transfer, sensitivity, costs, admission]:
        table(D / (f.__name__ + ".csv"), f())
