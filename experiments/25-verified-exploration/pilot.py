from gen import *
from measure import *

CS = [(op, store, k) for op in ["post", "pre"] for store in ["full", "reuse"] for k in [1, 4]] + [
    ("mask", "full", 4),
    ("scale", "full", 4),
    ("pre", "half", 4),
    ("pre", "zero", 4),
    ("pre", "reuse", 8),
]


def calibration():
    attempts = read(DATA / "calibration.json.gz")["attempts"]

    def score(a):
        vals = [int(l.split()[1]) for l in a["raw"].splitlines() if l.startswith("1 ")]
        return st.geometric_mean(st.median(vals[j::3]) for j in range(3))

    return min((a for a in attempts if a.get("proved")), key=score)["src"]


def pilot(label, cs, compare):
    CLOCK.clear()
    d = WORK / label
    initial = label in ("batch", "cohort") or label.startswith("solo")
    if initial:
        prep(d)
        for mod, cut in [("Engine", "-- Adapted"), ("Family", "theorem correct")]:
            text = (ROOT / (mod + ".lean")).read_text().split(cut)[0].rstrip() + "\n"
            (d / (mod + ".lean")).write_text(text)
            flags = ["-c", mod + ".c"] if mod == "Engine" else []
            run(d, "lean", "-j1", "-o", mod + ".olean", *flags, mod + ".lean")
    else:
        engine(d)
        library(d)
    src = source(cs)
    names = list(map(name, cs))
    if initial and compare:
        src += calibration().replace("import Start", "") + "\n"
        names += ["starter", "target"]
    elif compare:
        src += "\nnamespace Cal\n" + calibration().replace("import Start", "") + "\nend Cal\n" + "\n"
        names += ["starter", "Cal.target"]
    files = compile_src(d, src, names)
    out = certify(d, cs)
    if compare:
        from agents import CHECK

        (d / "CheckCal.lean").write_text(
            CHECK if initial else CHECK.replace("target", "Cal.target").replace("answer", "Cal.answer")
        )
        assert run(d, "lean", "-j1", "CheckCal.lean").endswith("ACCEPT\n")
    ids = range(len(names))
    first = sum(a["wall"] for a in CLOCK)
    edge = edges(d, ids)
    rows = [timed(d, ids, PILOT, 11)]
    if compare:
        link(d, 32)
        files["alt"] = sha((d / "bench").read_bytes())
        rows.append(timed(d, ids, PILOT, 13, 7))
    # Touch proof only and check the same public obligations again
    assert out == certify(d, cs)
    write(
        DATA / (label + ".json.gz"),
        dict(names=names, files=files, first=first, edge=edge, rows=rows, clock=CLOCK),
    )
    print(label, round(first, 3), flush=True)


if __name__ == "__main__":
    pilot("batch", CS, True)
    pilot("cohort", CS, False)
    for c in CS:
        pilot("solo" + name(c), [c], False)

ADDED = [(op, s, 1) for op in ["post", "scale"] for s in ["write", "skip"]]


def second():
    pilot("second", CS + ADDED, True)
    pilot("together", CS + ADDED, False)
    for c in CS + ADDED:
        pilot("one" + name(c), [c], False)
