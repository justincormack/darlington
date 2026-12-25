"""Replay study invariants from the archive, with optional clean Lean and native checks."""

from landscape import *
from paired import paired
from encoding import variants


def controls():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        engine(d)
        library(d)
        files = compile_src(d, source(U), NAMES)
        assert files == read(DATA / "build.json")["files"]
        assert certify(d, U) == get("cert-all")["log"]
        assert json.loads(json.dumps(inspect(d, 201))) == NATIVE
        edges(d, range(201))
        for bad in [
            "import Solution\ntheorem okwpostfull1 : Goal wpostfull2 := by sorry",
            "import Solution\naxiom okwpostfull1 : Goal wpostfull1",
            "import Solution\nimport Family\n" + bind(U[1]).replace("okwpostfull2", "okwpostfull1"),
        ]:
            try:
                certify(d, U[:1], bad)
            except RuntimeError as e:
                assert e.args[0][0][-1] == "Check.lean"
            else:
                raise AssertionError("checker accepted a negative control")
        print("clean build, all bindings, linked graphs, edge suite and negative controls passed")


def audit():
    try:
        group(0)
    except ValueError:
        pass
    else:
        raise AssertionError
    assert len({expr(c) for c in U}) == 200 and len(IDS) == 101
    assert all(not r["indirect"] for r in NATIVE)
    a, b, c = read(DATA / "controls.json")
    assert a["hash"] == b["hash"] != c["hash"]
    for label, count in zip(
        ["development", "inplace-mask", "reduced-post", "parameter", "all"], [151, 14, 22, 13, 200]
    ):
        cs = [c for c in U if label == "all" or split(c) == label]
        record = get("cert-" + label)
        assert len(cs) == count and record["proof"].endswith("".join(map(bind, cs)))
        assert record["log"].endswith("ACCEPT\n") and record["log"].count("AX ") == 2 * count
    for arm in "IT":
        ids = get("proof" + arm)["ids"]
        assert len(set(NATIVE[i]["hash"] for i in ids)) == 36
        assert get("proof" + arm + "-checked")[-1]["ids"] == ids
    assert get("encoding")["src"] == sha(variants()[0])
    assert all((get("resources")[3 * i + 2][0] <= 8193) == allowed(i, 4) for i in IDS)
    for p in get("pads"):
        for g in p["graph"]:
            i = int(next(k[4:] for k in g["symbols"] if k.startswith("scan")))
            assert g["hash"] == NATIVE[i]["hash"]
    assert len(set(p["binary"] for p in get("pads"))) == 4
    for k in ["special", "split", "literal"]:
        assert get(k)["log"].endswith("ACCEPT\n") and get(k)["edges"]
    for b in range(1, 4):
        for a in "AB":
            r = get(a + str(b))
            assert r["watched"]["requests"].count("deadline") == 7
            assert r["thread"] and r["status"] == 0
        seen = set()
        for j, att in enumerate(get(f"A{b}")["attempts"]):
            if att.get("proved") and att["src"] not in seen:
                seen.add(att["src"])
                src = att["src"] + "\n" + export(0, "starter") + export(1, "target")
                r = get(f"A{b}-{j}-native")
                assert sha(src) == r["files"]["Solution.lean"] and r["log"].endswith("ACCEPT\n")
        for q, t in enumerate(DEAD):
            assert len(set(winner(ready(arm, b, t, q), b, q) for arm in "BCD")) == 1
    for f, rows in [("delivery", evaluate()), ("paired", paired()), ("curves", curves())]:
        assert records(DATA / (f + ".csv")) == [{k: str(v) for k, v in row.items()} for row in rows], f
    assert list(outcomes()) == read(DATA / "space.json")["rows"]
    assert len(get("extensions")) == 12
    print("archive checks passed")


if __name__ == "__main__":
    audit()
    if "--clean" in sys.argv:
        controls()
