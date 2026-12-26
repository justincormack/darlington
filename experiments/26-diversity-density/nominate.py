"""All choices use public data. This module never imports the reserve evaluator."""

from portfolio import *
from collections import defaultdict
from decisions import excluded

STARTS = dict(
    lookup="direct hash bucket sorted merge".split(),
    pipeline="fused neutral banks selected columns".split(),
)
DEADLINES = (45, 90, 130, 170)
POLICIES = "C D A X portfolio local open auto H O0 O2 O3 random strata".split()
sources = {}
landscape = []
policies = []
sweeps = []
logs = []


def keep(t, s):
    k = code_id(t, s)
    assert sources.setdefault(k, s) == s
    return k


def measure(row, classes=range(4)):
    return st.geometric_mean(row["ns"][str(c)] for c in classes)


def charge(t, s, seed):
    r = training(t, s)
    return elapsed(r["build"]) + r["runs"][str(seed)]["wall"]


def screen_charge(r, mode):
    return elapsed(r["build"]) + r[mode]["wall"]


def option(t, f, s, score, end, action):
    return dict(id=keep(t, s), family=f, public=score, end=end, action=action)


def best(seq, horizon):
    return min((x for x in seq if x["end"] <= horizon), key=lambda x: x["public"])


def live(seq, t, f, b, offset, label):
    r = getlive(t, f, b)
    assert not r["changed"]
    for j, a in valid(r, r["limit"]):
        if j not in excluded.get(r["key"], []):
            seq.append(
                option(
                    t,
                    label,
                    a["src"],
                    lab.score(a["run"]),
                    offset + a["end"] - r["start"] / 1e9,
                    r["key"] + ":" + str(j),
                )
            )
    return offset + min(r["elapsed"], r["limit"])


def matched():
    for t in TASKS:
        for author, f, src in corpus(t):
            seq = []
            cost = 0
            for name, s in configurations(src):
                cost += charge(t, s, 37)
                o = option(t, f, s, train_score(t, s, 37), cost, name)
                seq.append(o)
                sweeps.append(dict(task=t, author=author, **o))

            def emit(route, b, h, cost, seq):
                x = best(seq, h)
                landscape.append(
                    dict(
                        task=t,
                        author=author,
                        route=route,
                        block=b,
                        horizon=h,
                        cost=cost,
                        start=seq[0]["id"],
                        **x,
                    )
                )

            emit("initial", 1, 80, seq[0]["end"], seq[:1])
            emit("auto", 1, 80, cost, seq)
            if not author:
                for b in range(1, 3 if f == BASE[t] else 2):
                    options = seq[:1]
                    used = live(options, t, f, b, 0, f)
                    for h in [40, 80]:
                        emit("agent", b, h, min(h, used), options)


def shortlist(t, b, ps, arm):
    start = time.perf_counter()
    screen = 0
    if arm == "auto":
        selected = ps
    elif arm == "random":
        selected = random.Random(2600 + b).sample(ps, 2)
    elif arm == "strata":
        selected = ps[1::-1]
    else:
        opt = 1 if arm == "H" else int(arm[1])
        values = []
        for p in ps:
            r = training(t, p["src"], opt)
            screen += (
                r["fast"]["wall"]
                if opt == 3 and p["attempt"] == -1
                else screen_charge(r, "fast")
            )
            values.append(measure(r["fast"]))
        selected = [ps[i] for i in sorted(range(len(ps)), key=values.__getitem__)[:2]]
    return selected, screen, time.perf_counter() - start


def campaigns():
    file = DATA / "selection.json"
    overheads = read(file) if file.exists() else {}
    pools = read(DATA / "portfolios.json.gz")
    for t, b in blocks():
        ps = pools[personal(t, b)]
        seed = 101 + b
        init = charge(t, ps[0]["src"], seed)
        for arm in POLICIES:
            seq = [option(t, BASE[t], ps[0]["src"], ps[0]["score"], init, "starter")]
            cost = init
            screen = selection = 0
            selected = []
            if arm in ["A", "X"]:
                cost = live(seq, t, arm, b, init, arm)
            elif arm != "C":
                if arm == "D":
                    selected = ps[:1]
                else:
                    for p in ps[1:]:
                        seq.append(
                            option(
                                t,
                                p["family"],
                                p["src"],
                                p["score"],
                                init + p["end"],
                                "discover:" + str(p["attempt"]),
                            )
                        )
                    cost += 90
                    if arm in ["local", "open"]:
                        cost = live(seq, t, arm, b, cost, arm)
                    elif arm != "portfolio":
                        selected, screen, selection = shortlist(t, b, ps, arm)
                        selection = overheads.setdefault(f"{t}-{b}-{arm}", selection)
                        cost += screen + selection
                for p in selected:
                    for name, s in tune.variants(p["src"]):
                        cost += charge(t, s, seed)
                        seq.append(
                            option(
                                t,
                                p["family"],
                                s,
                                train_score(t, s, seed),
                                cost,
                                p["file"] + ":" + name,
                            )
                        )
            for h in DEADLINES:
                eligible = [x for x in seq if x["end"] <= h]
                policies.append(
                    dict(
                        task=t,
                        block=b,
                        arm=arm,
                        horizon=h,
                        cost=min(h, cost),
                        init=init,
                        screen=screen,
                        selection=selection,
                        selected=" ".join(p["family"] for p in selected),
                        attempts=len(eligible),
                        **best(seq, h),
                    )
                )
            logs.append(dict(task=t, block=b, arm=arm, trace=seq))
    write(file, overheads)


def strict_controls():
    from decisions import stricter

    for x in landscape + policies:
        if x.get("route") == "agent":
            arm = x["family"]
            t = x["task"]
            start = x["start"]
            offset = 0
            seq = [
                option(
                    t,
                    arm,
                    sources[start],
                    train_score(t, sources[start], 37),
                    0,
                    "starter",
                )
            ]
        elif (
            x.get("arm") == "local"
            and x["task"] == "lookup"
            and x["block"] == 3
            and x["horizon"] == 170
        ):
            t = x["task"]
            arm = "local"
            offset = x["init"] + 90
            seq = [
                z
                for z in next(
                    v
                    for v in logs
                    if v["task"] == t and v["arm"] == arm and v["block"] == 3
                )["trace"]
                if z["end"] <= offset
            ]
        else:
            continue
        live(seq, t, arm, x["block"], offset, arm)
        key = f"{t}-{arm}-{x['block']}"
        eligible = [
            z
            for z in seq
            if not z["action"].startswith(key) or not stricter(key, sources[z["id"]])
        ]
        y = best(eligible, x["horizon"])
        yield dict(
            session=key,
            horizon=x["horizon"],
            original=x["id"],
            strict=y["id"],
            excluded=len(seq) - len(eligible),
        )


def freeze():
    matched()
    campaigns()
    table(DATA / "matched.csv", landscape)
    table(DATA / "sweeps.csv", sweeps)
    table(DATA / "nominations.csv", policies)
    write(DATA / "choices.json.gz", logs)
    keys = {x["id"] for x in landscape + policies + sweeps}
    strict = list(strict_controls())
    table(DATA / "strict.csv", strict)
    keys.update(row["strict"] for row in strict)
    write(DATA / "frozen.json.gz", {k: sources[k] for k in keys})
    print(len(keys), "distinct sources including all matched parameter controls")


if __name__ == "__main__":
    freeze()
