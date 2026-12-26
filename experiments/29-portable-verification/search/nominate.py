"""Public decisions before reserve. Zero-based trial ordinals. -1 = fallback."""

from study import *

EXCLUDED = {}


def sessions(partial=False):
    for wave in plan():
        for job in wave:
            p = DATA / (name(*job) + ".json.gz")
            if not partial or p.exists():
                yield read(p)


def starter(t, b=1):
    return read(DATA / "pilot.json")[t + str(b)]


def code(r, i):
    t, arm, b, c = r["job"]
    return starter(t, b) if i < 0 else r["attempts"][i]


def choices(r):
    for tier in ["ok", "tested"]:
        for limit in [short, long]:
            for cold in [False, True]:
                cutoff = limit - (22 if cold and r["job"][1] == "C" else 0)
                trials = [(1, 0, -1)] + [
                    (a["score"], a["end"], i)
                    for i, a in enumerate(r["attempts"])
                    if a[tier]
                    and a["end"] <= cutoff
                    and i not in EXCLUDED.get(r["key"], [])
                ]
                value, when, i = min(trials)
                a = code(r, i)
                yield dict(
                    key=r["key"],
                    tier=tier,
                    limit=limit,
                    cold=int(cold),
                    cutoff=cutoff,
                    score=value,
                    when=when,
                    pick=i,
                    binary=a["binary"],
                    proof=a.get("proofProgram", ""),
                )


def audit_packets():
    assert json.loads(json.dumps(manifest())) == read(DATA / "manifest.json")
    allr = list(sessions())
    assert len(set(r["thread"] for r in allr)) == len(allr) == 12
    for r in allr:
        t, a, b, c = r["job"]
        assert r["prompt"] == prompt(t, a) and r["target"] == starter(t, b)["ns"]
        assert r["key"] == name(t, a, b, c)
        assert set(r["changed"]) <= {"kernel.rs"}
        assert r["initial"]["trial.py"] == sha((ROOT / "trial.py").read_bytes())
        assert r["initial"]["kernel.rs"] == sha((ROOT / (t + ".rs")).read_bytes())
        assert r["initial"]["compiler.py"] == sha((PREV / "trial.py").read_bytes())
        assert r["initial"]["bench27.py"] == sha((OLD / "bench27.py").read_bytes())
        assert ("reuse.py" in r["initial"]) == (a == "C")
        extra = helpers(t, (OLD / "Models27.lean").read_text()) if a == "C" else ""
        goal = (ROOT / (t + ".lean")).read_text().replace("-- HELPERS", extra) + (
            ROOT / (t + ".eval")
        ).read_text()
        assert sha(goal) == r["initial"]["Goal.lean"]
        for z in r["attempts"]:
            if a == "A":
                assert z["kind"] == "rs" and z["seq"] == FULL
            if z["tested"]:
                assert z["score"] == max(x / y for x, y in zip(z["ns"], r["target"]))
            if z["ok"]:
                assert (
                    sha(
                        goal.replace(
                            "-- PROOF",
                            "\n".join("  " + l for l in z["proof"].splitlines()),
                        )
                    )
                    == z["proofProgram"]
                )
    return [v for r in allr for v in choices(r)]


def inspect(r):
    print(r["key"], r["changed"], r["status"], r["usage"])
    print([(a["cutoff"], a["pick"], round(a["score"], 3)) for a in choices(r)])
    seen = set()
    for i, z in enumerate(r["attempts"]):
        print(
            i,
            round(z["end"], 1),
            z["kind"],
            z["seq"],
            z["ok"],
            round(z.get("score", -1), 3),
            z.get("error", "")[:90],
        )
        if z["proof"] not in seen:
            seen.add(z["proof"])
            print(z["proof"])
    for i in sorted(set(v["pick"] for v in choices(r)) - {-1}):
        print("chosen", i, code(r, i)["src"])


if __name__ == "__main__":
    if sys.argv[1] == "inspect":
        for r in sessions(True):
            if len(sys.argv) == 2 or r["key"] in sys.argv[2:]:
                inspect(r)
    if sys.argv[1] == "freeze":
        table(DATA / "nominations.csv", audit_packets())
