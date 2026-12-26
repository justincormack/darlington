"""Public choices, unmodified by any independent test result."""

from study import *
from collections import Counter

# Session-keyed, zero-based public attempt ordinals. Excluded attempts still cost time.
excluded = {}


def sessions(partial=False):
    for job in (j for wave in plan() for j in wave):
        p = DATA / (key(*job) + ".json.gz")
        if not p.exists() and partial:
            continue
        yield read(p)


def score(ns, goal):
    return max(v / r for v, r in zip(ns, goal))


def choices(r):
    target = r["controls"]["full"]["ns"]
    for limit in [40, 80]:
        seq = [(-1, score(r["controls"]["lean"]["ns"], target))]
        seq.extend(
            (i, score(z["ns"], target))
            for i, z in enumerate(r["attempts"])
            if z["ok"] and z["end"] <= limit and i not in excluded.get(r["key"], [])
        )
        pick, value = min(seq, key=lambda row: row[1])
        yield dict(limit=limit, pick=pick, value=value)


def code(r, pick):
    if pick == -1:
        return dict(src=r["starter"], passes=base, source="rs", **r["controls"]["lean"])
    return r["attempts"][pick]


def summary(r):
    at = r["attempts"]
    controls = sum(z["passes"] != base or z["source"] != "rs" for z in at)
    print(
        r["key"],
        r["changed"],
        r["status"],
        len(at),
        sum(x["ok"] for x in at),
        controls,
        [(x["pick"], round(x["value"], 3)) for x in choices(r)],
    )
    print(
        "decision access",
        [
            (f, sum(f in x[0] for x in r["commands"] if len(x) > 1))
            for f in ["notes.txt", "trace.txt", "changes.ll", "delta.txt", "early.ll"]
        ],
    )
    print("pipelines", Counter(x["passes"] for x in at).most_common(4))
    for c in choices(r):
        a = code(r, c["pick"])
        print(
            c["limit"],
            a["source"],
            len(a["src"]),
            a["passes"],
            " ".join(a["src"].split())[:175],
        )
    for i, a in enumerate(at):
        if (
            a["source"] == "ll"
            or "scratch." in a["src"]
            or re.search(r"\bstatic\s+mut\b", a["src"])
        ):
            print("review", i, a["source"], len(a["src"]))


def freeze():
    allr = list(sessions())
    assert len(allr) == len(set(r["thread"] for r in allr)) == 18
    goals = read(DATA / "goals.json")
    for r in allr:
        t, a, b, c = r["job"]
        assert r["controls"] == goals[t + str(b)]
        assert r["prompt"] == prompt(t, a)
        assert set(r["changed"]) <= {"kernel.rs"}
        assert r["starter"] == (OLD / t / "start.rs").read_text()
        assert r["initial"]["kernel.rs"] == sha(r["starter"].encode())
        assert r["initial"]["trial.py"] == sha((ROOT / "trial.py").read_bytes())
        if a != "A":
            evidence = read(DATA / (t + "-evidence.json.gz"))
            assert all(
                sha(content.encode()) == r["initial"][name]
                for name, content in evidence.items()
            )
        if a != "C":
            assert all(
                x["source"] == "rs" and x["passes"] == base for x in r["attempts"]
            )
    write(DATA / "nominations.json", {r["key"]: list(choices(r)) for r in allr})


if __name__ == "__main__":
    if "inspect" in sys.argv:
        for r in sessions(True):
            if len(sys.argv) == 2 or re.search(sys.argv[2], r["key"]):
                summary(r)
    else:
        freeze()
