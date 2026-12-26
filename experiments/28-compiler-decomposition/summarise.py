"""Derive scores from retained observations. No execution of candidate code."""

from hold import *
from functools import lru_cache

routes = read(D / "routes.json.gz")
raw = read(D / "observations.json.gz")
assert read(D / "frozen.json.gz") == dict(
    assignments={k: assign(k) for k in CASES}, policies=POL
)
observed = {(r["case"], r["label"], r["binary"], r["seed"]): r for r in raw}
assert len(observed) == len(raw)
PAIRS = [
    ("b0", "b1"),
    ("b0", "b2"),
    ("b0", "b3"),
    ("b0", "bir"),
    ("c0", "c1"),
    ("c1", "c2"),
    ("c1", "c3"),
    ("c0", "cir"),
    ("h0", "h1"),
    ("g0", "g1"),
    ("g0", "g2"),
]


def geo(xs):
    return st.geometric_mean(xs)


def norm(v):
    return round(v, 6)


def get(k, label, arm, i, seed):
    h = routes[k]["tested"]["cond"][label][arm]
    r = observed[k, label, h, seed]
    return r["ns"][i] if i >= 0 else geo(r["ns"])


def nums(k, arm, c, pad, shift=False):
    label = ("shift" if shift else "reserve") + "-" + str(pad)
    return [get(k, label, arm, c, s + 1000 * shift) for s in SEEDS]


def base(k, shift=False):
    return (
        "asm"
        if k.endswith("asm")
        else "standard"
        if not shift and not routes[k]["admit"]["ok"]
        else "full"
    )


def relative(k, arm, c, pad, shift=False):
    return [
        x / y
        for x, y in zip(
            nums(k, arm, c, pad, shift), nums(k, base(k, shift), c, pad, shift)
        )
    ]


def ratio(k, arm, c=-1, shift=False):
    return geo(st.median(relative(k, arm, c, p, shift)) for p in PADS)


def absolute(k, arm, c=-1, shift=False):
    return geo(st.median(nums(k, arm, c, p, shift)) for p in PADS)


def worst(k, arm, shift=False):
    return max(
        st.median(relative(k, arm, c, p, shift))
        for c in range(1 if shift else 4)
        for p in PADS
    )


def category(x):
    return "below" if x < 1 / 1.05 else "above" if x > 1.05 else "within"


guards = read(D / "guards.json.gz")


@lru_cache
def builds_for(k):
    return read(D / "builds" / (k + ".json.gz"))


def compliant(k, p):
    b = builds_for(k)[idp(p) + "-0"]
    if vec(CASES[k]["task"]):
        return "error" not in guards[b["obj"]]
    return max(b["graph"]["peak"]) <= 64 * 1024**2


def scores():
    for k, r in routes.items():
        for shift in [False, True]:
            for arm in r["tested"]["cond"][("shift" if shift else "reserve") + "-16"]:
                eligible = r["admit"]["ok"] and compliant(
                    k, POL[r["tested"]["assignment"][arm]]
                )
                score = worst(k, arm, shift)
                for c in [-1] if shift else [-1, 0, 1, 2, 3]:
                    yield dict(
                        case=k,
                        task=CASES[k]["task"],
                        split=CASES[k]["split"],
                        eligible=int(eligible),
                        arm=arm,
                        policy=r["tested"]["assignment"][arm],
                        reference=base(k, shift),
                        regime="shift" if shift else "mix" if c == -1 else c,
                        ns=round(absolute(k, arm, c, shift), 2),
                        ratio=norm(ratio(k, arm, c, shift)),
                        r16=norm(st.median(relative(k, arm, c, 16, shift))),
                        r48=norm(st.median(relative(k, arm, c, 48, shift))),
                        worst=norm(score),
                        qualifies=int(eligible and score <= 1.05 and arm != "asm"),
                    )


def interactions():
    for a, b in PAIRS:
        for name in ("min", "family"):
            for c in [-1, 0, 1, 2, 3, 4]:
                shift = c == 4
                i = -1 if shift else c
                per = []
                directions = []
                for pad in PADS:
                    x = relative(a, name, i, pad, shift)
                    y = relative(b, name, i, pad, shift)
                    vals = [u / v for u, v in zip(y, x)]
                    med = st.median(vals)
                    per.append(med)
                    cat = category(med)
                    directions.append(
                        cat
                        if sum(category(n) == cat for n in vals) >= 4
                        else "uncertain"
                    )
                status = (
                    directions[0] if directions[0] == directions[1] else "uncertain"
                )
                yield dict(
                    original=a,
                    explicit=b,
                    arm=name,
                    regime="mix" if c == -1 else c,
                    old_ns=round(absolute(a, name, i, shift)),
                    old_full=round(absolute(a, "full", i, shift)),
                    new_ns=round(absolute(b, name, i, shift)),
                    new_full=round(absolute(b, "full", i, shift)),
                    old_ratio=norm(ratio(a, name, i, shift)),
                    new_ratio=norm(ratio(b, name, i, shift)),
                    r16=norm(per[0]),
                    r48=norm(per[1]),
                    interaction=norm(geo(per)),
                    status=status,
                    full_hurts=int(
                        any(ratio(k, name, i, shift) < 1 / 1.05 for k in [a, b])
                    ),
                )


def profiles():
    for k, r in routes.items():
        case = CASES[k]
        builds = read(D / "builds" / (k + ".json.gz"))
        for key, b in builds.items():
            assert key == idp(b["policy"]) + "-" + str(b["pad"])
            if "error" in b:
                continue
            g = b["graph"]
            assert all(run["status"] == 0 for run in b["cmd"])
            yield dict(
                case=k,
                placement=b["pad"],
                policy=key.split("-")[0],
                name=next((a for a, p in POL.items() if p == b["policy"]), ""),
                resource_ok=int(compliant(k, b["policy"])),
                binary=g["binary"],
                graph=g["hash"],
                object=b["obj"],
                ir=b.get("ir", ""),
                entry=g["entry"],
                mod64=g["entry"] % 64,
                bytes=g["size"],
                calls=g.get("calls", g.get("ops", {}).get("call", 0)),
                instructions=g.get("instructions", sum(g.get("ops", {}).values())),
                peak=max(g.get("peak", [""])),
                passes=len(b.get("passes", [])),
                wall=b["wall"],
                cpu=sum(x["cpu"] for x in b["cmd"]),
            )


def audit():
    assert read(D / "corpus.json.gz") == CASES
    for k, r in routes.items():
        tested = r["tested"]
        assert tested["usable"] == r["admit"]["ok"]
        if tested["usable"]:
            assert tested["assignment"] == assign(k)
        builds = read(D / "builds" / (k + ".json.gz"))
        for label, mapping in tested["cond"].items():
            pad = int(label.split("-")[-1])
            if label.startswith("reserve"):
                assert set(mapping) == set(tested["assignment"])
            for arm, h in mapping.items():
                b = builds[idp(POL[tested["assignment"][arm]]) + "-" + str(pad)]
                assert b["graph"]["binary"] == h
                if not compliant(k, b["policy"]):
                    assert arm == "add-ipa" and k in ("b2", "b3")
                if "peak" in b["graph"]:
                    assert max(b["graph"]["peak"]) <= 64 * 1024**2
                for seed in SEEDS:
                    x = observed[
                        k, label, h, seed + 1000 * int(label.startswith("shift"))
                    ]
                    assert (
                        len(x["ns"]) == (1 if label.startswith("shift") else 4)
                        and x["status"] == 0
                    )
    print(
        "validated", len(routes), "replay records and", len(raw), "process measurements"
    )


if __name__ == "__main__":
    audit()
    table(D / "scores.csv", scores())
    table(D / "interactions.csv", interactions())
    table(D / "builds.csv", profiles())
