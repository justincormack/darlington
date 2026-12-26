"""Summaries from frozen decisions. Route selection never uses held-out timings."""

from nominate import *
from evaluate import *
from itertools import combinations
from functools import partial


def rounded(x):
    return round(x, 5)


@lru_cache(None)
def ref(t):
    return min(
        [code_id(t, seed_src(t, f)) for f in FAMILIES[t]],
        key=lambda k: ns(k, seeds=CONF),
    )


def times():
    for k in read(DATA / "frozen.json.gz"):
        r = outcome(k)
        t = r["task"]
        if "error" in r:
            continue
        g = r["build"]["graph"]
        for c in ["mix", *range(6)]:
            cs = range(4) if c == "mix" else [c]
            peak, build, batch = (
                ("", "", "")
                if c == "mix"
                else next(x[1:] for x in r["allocation"]["rows"] if x[0] == c)
            )
            yield dict(
                id=k,
                task=t,
                regime=c,
                confirm=round(ns(k, cs, CONF)),
                reserve=round(ns(k, cs)),
                ratio=rounded(relative(k, ref(t), cs)),
                peak=peak,
                index_ns=build,
                batch_ns=batch,
                stress_peak=max(r["peakExtra"]),
                fingerprint=g["hash"],
                bytes=g["bytes"],
                address=g["root"],
                text=r["build"]["text"],
            )


def enrich(rows):
    for r in rows:
        k = r["id"]
        t = r["task"]
        ok = "error" not in outcome(k)
        yield dict(
            **r,
            valid=int(ok),
            reference=ref(t),
            reserve_ns=round(ns(k)) if ok else "",
            ratio=rounded(relative(k, ref(t))) if ok else "",
            gain=rounded(1 / relative(k, r["start"])) if ok and "start" in r else "",
            competitive=int(ok and relative(k, ref(t)) <= 1.05),
        )


def rank(x):
    return [sorted(x).index(v) + 1 for v in x]


def rho(x, y):
    if len(set(x)) == 1 or len(set(y)) == 1:
        return 0
    return st.correlation(rank(x), rank(y))


def partial_rank(x, y, z):
    a, b, c = rho(x, y), rho(x, z), rho(y, z)
    den = (1 - b * b) * (1 - c * c)
    return (a - b * c) / math.sqrt(den) if den > 1e-10 else None


def pools(t):
    rows = [r for r in records(DATA / "matched.csv") if r["task"] == t]
    for group, route, a, h in [
        ("auto", "auto", 0, 80),
        ("alternate", "auto", 1, 80),
        ("agent40", "agent", 0, 40),
        ("agent", "agent", 0, 80),
        ("repeat", "agent", 0, 80),
    ]:
        cohort = [
            r
            for r in rows
            if r["route"] == route
            and int(r["author"]) == a
            and int(r["horizon"]) == h
            and int(r["block"]) == 1 + int(group == "repeat" and r["family"] == BASE[t])
        ]
        assert len(cohort) == 5
        yield group, cohort


def fidelity():
    sources = read(DATA / "frozen.json.gz")
    for t in TASKS:
        for group, rows in pools(t):
            for subset, rs in [("all", rows), ("held", rows[3:]), ("known", rows[:3])]:
                for regime in [
                    "mix",
                    "0",
                    "1",
                    "2",
                    "3",
                    "4",
                    "5",
                    "4-stale",
                    "5-stale",
                ]:
                    cs = range(4) if regime == "mix" else [int(regime[0])]
                    screen = range(4) if regime.endswith("stale") else cs
                    start = [ns(r["start"], cs) for r in rs]
                    final = [ns(r["id"], cs) for r in rs]
                    possible = min(final)
                    assert all(math.isfinite(x) for x in start + final)
                    good = {i for i, x in enumerate(final) if x <= 1.05 * possible}
                    gain = [x / y for x, y in zip(start, final)]
                    for opt, mode in [(-1, "rule")] + [
                        (o, m) for o in range(4) for m in ["fast", "long"]
                    ]:
                        price = cc = link = timing = 0
                        if opt < 0:
                            scores = [STARTS[t].index(r["family"]) for r in rs]
                        else:
                            obs = [training(t, sources[r["start"]], opt) for r in rs]
                            scores = [measure(r[mode], screen) for r in obs]
                            price = sum(screen_charge(r, mode) for r in obs)
                            cc = sum(r["build"]["cc"]["wall"] for r in obs)
                            link = sum(r["build"]["ld"]["wall"] for r in obs)
                            timing = sum(r[mode]["wall"] for r in obs)
                        order = sorted(range(len(rs)), key=scores.__getitem__)
                        rev = ties = 0
                        for i, j in combinations(order, 2):
                            if (opt >= 0 and scores[j] <= scores[i] * 1.05) or max(
                                final[i], final[j]
                            ) <= 1.05 * min(final[i], final[j]):
                                ties += 1
                            elif final[i] > 1.05 * final[j]:
                                rev += 1
                        partial_gain = partial_rank(scores, gain, start)
                        for size in sorted(set([1, 2, len(rs)])):
                            top = order[:size]
                            choice = min(top, key=lambda i: float(rs[i]["public"]))
                            time0 = sum(float(rs[i]["cost"]) for i in top)
                            if opt == 3 and group in ["auto", "alternate"]:
                                time0 -= sum(elapsed(obs[i]["build"]) for i in top)
                            loss = min(final[i] for i in top) / possible
                            yield dict(
                                task=t,
                                group=group,
                                subset=subset,
                                regime=regime,
                                method="rule" if opt < 0 else f"O{opt}-{mode}",
                                size=size,
                                survivors=" ".join(rs[i]["family"] for i in top),
                                recall=rounded(len(set(top) & good) / len(good)),
                                harm=int(loss > 1.05),
                                loss=rounded(loss),
                                choice=rs[choice]["family"],
                                actual=rounded(final[choice] / possible),
                                rho=rounded(rho(scores, final)),
                                ties=ties,
                                reversals=rev,
                                rho_return=rounded(rho(scores, gain)),
                                partial_return=""
                                if partial_gain is None
                                else rounded(partial_gain),
                                cc=rounded(cc),
                                link=rounded(link),
                                timing=rounded(timing),
                                screen=rounded(price),
                                cost=rounded(price + time0),
                            )


def pair_table():
    for t in TASKS:
        for pad in [0, 4, 36, 16, 48]:
            p = read(DATA / f"pair-{t}-{pad}.json.gz")
            runs = defaultdict(dict)
            for r in p["runs"]:
                runs[r["id"]][r["seed"]] = measure(r)
            for k, times0 in sorted(runs.items()):
                g = outcome(k)["build"]["graph"]
                h = p["builds"][k]["graph"] if pad else g
                yield dict(
                    task=t,
                    pad=pad,
                    cpu=p["cpu"],
                    id=k,
                    root=h["root"],
                    mod64=h["root"] % 64,
                    same=int(g["hash"] == h["hash"]),
                    ns=round(st.median(times0.values())),
                    ratio=rounded(st.median(times0[i] / runs[ref(t)][i] for i in RES)),
                )


def ledger():
    for p in sorted((DATA / "live").glob("*.gz")):
        r = read(p)
        a = r["attempts"]
        u = r["usage"] or {}
        cmds = [
            h
            for x in a
            for h in [
                x.get("build", {}).get("cc"),
                x.get("build", {}).get("ld"),
                x.get("run"),
            ]
            if h
        ]
        eligible = valid(r, r["limit"])
        yield dict(
            task=r["task"],
            arm=r["arm"],
            block=r["block"],
            key=r["key"],
            cpu=r["cpu"],
            wall=r["elapsed"],
            status=r["status"],
            tool_s=rounded(sum(x["wall"] for x in cmds)),
            cpu_s=rounded(sum(x["cpu"] for x in cmds)),
            commands=sum(len(x) > 1 for x in r["commands"]),
            submitted=len(a),
            unique=len(set(x["source"] for x in a)),
            public_fail=sum("error" in x for x in a),
            eligible=len(eligible) - len(excluded.get(r["key"], [])),
            late=sum("run" in x and x["opt"] == 3 for x in a) - len(eligible),
            input=u.get("input_tokens", ""),
            output=u.get("output_tokens", ""),
            cached=u.get("cached_input_tokens", ""),
        )


if __name__ == "__main__":
    table(DATA / "times.csv", times())
    table(DATA / "delivery.csv", enrich(records(DATA / "nominations.csv")))
    table(DATA / "landscape.csv", enrich(records(DATA / "matched.csv")))
    table(DATA / "sessions.csv", ledger())
    write(DATA / "fidelity.json.gz", list(fidelity()))
    if (DATA / "pair-lookup-4.json.gz").exists():
        table(DATA / "pairs.csv", pair_table())
