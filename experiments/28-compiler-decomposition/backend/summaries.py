"""Verify archived joins. Build comparison tables without running native code."""

from timing import *


def table(name, rows):
    rows = list(rows)
    with (D / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def audit():
    for s in TASK:
        rows = read(D / (s + ".json.gz"))
        assert rows["ref"]["src"] == source(s)
        if s == "asm":
            continue
        assert rows["F-O3"]["object"] == rows["exp-O3"]["object"]
        assert rows["F-O3"]["object"] == rows["B-O3"]["object"]
        assert rows["F-O3"]["pads"]["0"]["linked"] == rows["ref"]["pads"]["0"]["linked"]
        for n, back in product(PIPES, BACK):
            r = rows[n + "-" + back]
            assert not r.get("failure")
            assert r["input"] == rows[n + "-O3"]["input"]
            assert r["bounded"] and r["extra"]
            assert not any(x["rc"] for x in r["tools"])
        for k, x in machine[s]["checkpoints"].items():
            if "source" in x:
                assert sha(x["source"].encode()) == x["digest"]
                assert metrics(x["source"]) == x["stats"]
        for k, x in machine[s]["variants"].items():
            if "reuse" in x:
                assert x["object"] == rows[x["reuse"]]["object"]
            else:
                assert x["bounded"] and x["extra"]
    assert (
        digest(P / "driver.c") == manifest["driver"]
        and digest(P / "abi.s") == manifest["abi"]
    )
    jobs = manifest["jobs"]
    assert refs == {(s, k, j["n"]): id for id, j in jobs.items() for s, k in j["uses"]}
    assert set(jobs) == set(samples["runs"])
    rng = random.Random(2805)
    expected = []
    ordered = sorted(jobs)
    for v in SEEDS:
        rng.shuffle(ordered)
        expected.extend([[v, i] for i in ordered])
    assert expected == samples["order"]
    for id, rs in samples["runs"].items():
        assert [r["seed"] for r in rs] == list(SEEDS)
        assert all(r["rc"] == 0 and len(r["rows"]) == 28 for r in rs)
    print(
        "Archived routes, linked binaries, scored process runs:",
        len(candidates),
        len(jobs),
        len(expected),
    )


def fmt(x):
    return "" if x is None else round(x, 5)


def linked():
    for (s, k), r in candidates.items():
        for p in PADS:
            g = r["pads"][str(p)]
            v = refs[s, k, p]
            row = samples["runs"][v]
            ns = [st.median(values[s, k, p, j, i] for j in SEEDS) for i in range(5)]
            yield dict(
                source=s,
                route=k,
                pad=p,
                entry=g["entry"],
                mod64=g["entry"] % 64,
                bytes=g["size"],
                rodata=g["rodata"],
                ins=g["n"],
                moves=sum(n for op, n in g["ops"].items() if "mov" in op),
                calls=g["ops"].get("call", 0),
                external=len(g["external"]),
                graph=g["graph"],
                object=r["object"],
                exe=g["bin"],
                **{f"ns_{i}": fmt(n) for i, n in enumerate(ns[:4])},
                mix=fmt(ns[4]),
                first_ns=fmt(
                    st.median(
                        st.geometric_mean(
                            [
                                st.median(
                                    first for c, first, _, _ in x["rows"] if c == i
                                )
                                for i in range(4)
                            ]
                        )
                        for x in row
                    )
                ),
                sibling_ticks=sum(x["busy"] for x in row),
            )


def contrasts():
    for s, k in candidates:
        if s == "asm":
            yield "assembly", s, k, "direct", "F-O3"
        elif k in [n + "-" + b for n, b in product(PIPES, BACK)]:
            n, b = k.split("-")
            if b != "O3":
                yield "backend", s, k, s, n + "-O3"
            if n != "F":
                yield "middle", s, k, s, "F-" + b
        elif k != "F-O3":
            yield "replay", s, k, s, "F-O3"


def ratio(rows, mode, s, k, t, l, inter):
    for c in range(5):
        ratios = []
        filtered = []
        counts = []
        for p in PADS:
            vs = []
            ws = []
            for j in SEEDS:
                v = values[s, k, p, j, c] / values[t, l, p, j, c]
                clean = not (busy[s, k, p, j] or busy[t, l, p, j])
                if inter:
                    v /= values["scan", k, p, j, c] / values["scan", l, p, j, c]
                    clean = clean and not (
                        busy["scan", k, p, j] or busy["scan", l, p, j]
                    )
                vs.append(v)
                if clean:
                    ws.append(v)
            ratios.append(st.median(vs))
            filtered.append(st.median(ws) if ws else None)
            counts.append(
                [
                    sum(test(x) for x in vs)
                    for test in [
                        lambda x: x < 1 / 1.05,
                        lambda x: x > 1.05,
                        lambda x: 1 / 1.05 <= x <= 1.05,
                        lambda x: x <= 1.05,
                    ]
                ]
            )
        label = next(
            (
                v
                for i, v in enumerate(["below", "above", "equivalent"])
                if min(q[i] for q in counts) >= 4
            ),
            "unresolved",
        )
        rows.append(
            dict(
                mode=mode,
                source=s,
                route=k,
                refsource=t,
                refroute=l,
                regime=str(c) if c != 4 else "mix",
                pad0=fmt(ratios[0]),
                pad32=fmt(ratios[1]),
                ratio=fmt(st.geometric_mean(ratios)),
                clean=fmt(st.geometric_mean(filtered)) if all(filtered) else "",
                label=label,
                within=int(min(q[-1] for q in counts) >= 4),
            )
        )


def machine_table():
    for s, doc in machine.items():
        for category in ["checkpoints", "frames"]:
            for tag, r in doc[category].items():
                rows = r["stats"]
                yield dict(
                    source=s,
                    category=category,
                    stage=tag,
                    functions=len(rows),
                    **{
                        k: sum(q[k] for q in rows)
                        for k in [
                            "n",
                            "copies",
                            "referenced",
                            "spillSlots",
                            "loads",
                            "stores",
                        ]
                    },
                    max_span=max(q["max_span"] for q in rows),
                    max_frame=max(q["frame"] for q in rows),
                    opcode_hash=sha("".join(q["opsHash"] for q in rows).encode()),
                )


if __name__ == "__main__":
    machine = read(D / "machine.json.gz")
    samples = read(D / "samples.json.gz")
    manifest = read(D / "manifest.json.gz")
    candidates = {(s, k): r for s, k, r in entries()}
    refs = {
        (s, k, p): f"{TASK[s]}-{p}-{r['pads'][str(p)]['bin']}"
        for (s, k), r in candidates.items()
        for p in PADS
    }
    audit()
    values = {}
    busy = {}
    for (s, k, p), id in refs.items():
        for r in samples["runs"][id]:
            key = s, k, p, r["seed"]
            a = times(r["rows"])
            busy[key] = r["busy"]
            for c, x in enumerate([*a, st.geometric_mean(a)]):
                values[(*key, c)] = x
    table("linked.csv", linked())
    table("machine.csv", machine_table())
    rows = []
    for mode, s, k, t, l in contrasts():
        ratio(rows, mode, s, k, t, l, False)
        if s == "avx" and mode in ["middle", "backend"]:
            ratio(rows, mode + "-interaction", s, k, t, l, True)
    table("ratios.csv", rows)
