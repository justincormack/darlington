"""Supplement only. Reuse reserve.py, scoped to fresh directory and seeds."""

from fresh import *
import reserve as v
from audit import measurements, public_cost
from session import records

v.SEEDS = (250211, 250229, 250241, 250253, 250271)
import audit

audit.SEEDS = v.SEEDS
v.MEASURE = WORK / "fresh-reserve"
e1 = read(E / "data/cold-E1.json.gz")
assert e1["attempts"][-1]["ok"] and e1["attempts"][-1]["src"] == src
cost = e1["attempts"][-1]["elapsed"] + 36


def trials():
    for job in jobs():
        r = read(D / ("fresh-" + str(job[2]) + ".json.gz"))
        assert tuple(r["job"]) == job
        prev = read(DATA / ("compact-C" + str(job[2]) + ".json.gz"))
        assert r["prompt"] == prev["prompt"]
        assert r["target"] == prev["target"]
        assert set(r["changed"]) <= {"kernel.rs"}
        assert r["initial"]["Goal.lean"] == sha(goal())
        for f, h in prev["initial"].items():
            if f not in ("origin", "Goal.lean"):
                assert r["initial"][f] == h
        yield r


def selected(r):
    for limit in (50, 105):
        for cold in [0, 1]:
            cutoff = max(0, limit - cost * cold)
            score, when, pick = min(
                [(1, 0, -1)]
                + [
                    (z["score"], z["end"], i)
                    for i, z in enumerate(r["attempts"])
                    if z["ok"] and z["end"] <= cutoff
                ]
            )
            yield dict(
                key=r["key"],
                limit=limit,
                cold=cold,
                cutoff=cutoff,
                pick=pick,
                score=score,
                when=when,
            )


def decisions():
    rs = list(trials())
    assert len(set(r["thread"] for r in rs)) == 3
    return [x for r in rs for x in selected(r)]


def records_for_reserve():
    assert records(D / "choices.csv") == [
        {k: str(v) for k, v in x.items()} for x in decisions()
    ]
    specs = dict(names={}, builds={})
    proofs = {}

    def add(label, z):
        key = v.uid("compact", z)
        specs["names"][label] = key
        specs["builds"][key] = dict(
            t="compact",
            **{
                k: z[k]
                for k in ["kind", "seq", "src", "obj", "binary", "bc", "input"]
                if k in z
            },
        )

    add("compact", starter("compact"))
    for r in trials():
        for z in r["attempts"]:
            if z["ok"]:
                proofs[z["proofProgram"]] = dict(
                    t="compact", arm="C", witness=z["witness"], proof=z["proof"]
                )
        for x in selected(r):
            add(r["key"] + "/" + str(x["pick"]), code(r, x["pick"]))
    # Retest the earlier frozen long B/C choices as context on the same fresh seeds.
    for r in sessions():
        if r["job"][0] == "compact" and r["job"][1] != "A":
            x = next(
                x
                for x in choices(r)
                if x["tier"] == "ok" and x["limit"] == 105 and not x["cold"]
            )
            add(r["key"], code(r, x["pick"]))
    return specs, proofs


def execute():
    os.sched_setaffinity(0, {5})
    st, c = time.time(), cpu()
    spec, p = records_for_reserve()
    v.helpers = replacement
    proofs = dict(map(v.prove, p.items()))
    # What was actually needed? Remove the block contract but retain the
    # E1 induction lemma. The original target and examples stay unchanged.
    for h, pr in proofs.items():
        direct = library[
            library.index("theorem direct_filter_eq") : library.index(
                "theorem block_step"
            )
        ]
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            path = Path(tmp)
            (path / "Goal.lean").write_text(goal().replace(library, direct))
            try:
                ax, _ = theorem(path, pr["proof"])
                pr["onlyDirect"] = ax
            except ValueError as e:
                pr["onlyDirect"] = str(e)

    results = dict(map(v.compile_case, spec["builds"].items()))
    assert all(z["ok"] for z in results.values())
    rows = v.paired(spec, results)
    write(
        D / "reserve.json.gz",
        dict(
            spec=spec,
            proofs=proofs,
            results=results,
            measurements=rows,
            start=st,
            end=time.time(),
            cpu=cpu() - c,
        ),
    )


def costs(r):
    return dict(public_cost(dict(r, key="compact-" + r["key"])), key=r["key"])


def inspect():
    for r in trials():
        print(r["key"], costs(r), list(selected(r)))
        print("proofs", set(z["proof"] for z in r["attempts"] if z["ok"]))
        for i in set(x["pick"] for x in selected(r)) - {-1}:
            z = code(r, i)
            print(i, z["kind"], z["seq"], z["src"][:800], z["src"][-300:])


def verify():
    d = read(D / "reserve.json.gz")
    spec, p = records_for_reserve()
    assert spec == d["spec"] and set(p) == set(d["proofs"])
    assert not ({r["thread"] for r in trials()} & {r["thread"] for r in sessions()})
    for key, z in d["results"].items():
        assert z["ok"] and z["obj"] == spec["builds"][key]["obj"]
        assert z["links"]["0"]["binary"] == spec["builds"][key]["binary"]
        assert all(
            g["witness"] == starter("compact")["witness"] for g in z["links"].values()
        )
    for h, z in p.items():
        program = goal().replace(
            "-- PROOF", "\n".join("  " + line for line in z["proof"].splitlines())
        )
        assert sha(program) == h
        assert d["proofs"][h]["proof"] == z["proof"]
        assert z["witness"] == starter("compact")["witness"]
        if "direct_filter_eq" in z["proof"] and "block_step" not in z["proof"]:
            assert "Unknown identifier" in d["proofs"][h]["without"]
            assert set(d["proofs"][h]["onlyDirect"].split(", ")) <= {
                "propext",
                "Classical.choice",
                "Quot.sound",
            }
    rows, s = measurements(d)
    tables = {
        "classes": rows,
        "costs": [costs(r) for r in trials()],
        "scores": [dict(label=k, build=i, **s[i]) for k, i in spec["names"].items()],
    }
    for f, x in tables.items():
        path = D / (f + ".csv")
        if "run" in sys.argv:
            table(path, x)
        assert records(path) == [{k: str(v) for k, v in y.items()} for y in x]
    print("seconds", d["end"] - d["start"], d["cpu"])
    print([(k, p.get("without", "")[:90]) for k, p in d["proofs"].items()])
    for row in tables["scores"]:
        print(row["label"], row["pad0"], row["pad32"], row["worst"])


if __name__ == "__main__":
    if "inspect" in sys.argv:
        inspect()
    elif "freeze" in sys.argv:
        table(D / "choices.csv", decisions())
    else:
        if "run" in sys.argv:
            execute()
        verify()
