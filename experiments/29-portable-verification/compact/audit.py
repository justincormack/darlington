"""Independent rebuilds use separate scratch space. Audit by default from archives."""

from external import entries, constants
from assembly import adapt
from bridge import generate
from blocks import *
import tempfile
import fixed


def audit(rebuild=False):
    m = read(D / "manifest.json")
    v = read(D / "checks.json.gz")
    ext = read(D / "external.json.gz")
    lean = read(D / "lean.json")
    assert m["sources"] == sources()
    assert m["driver"] == digest(P / "driver.c") and m["abi"] == digest(P / "abi.s")
    assert sorted(v) == sorted(m["cases"])
    for tag, c in m["cases"].items():
        r = v[tag]
        k = c["k"]
        assert c["src"] == sha(m["sources"][k])
        assert c["binary"] == r["obj"]["binary"] and r["cert"] == check(r["obj"], k)
        assert [q["rc"] for q in r["guard"]["cmd"]] == [0] * 6 + [
            (-11 if k in ("c1", "packed", "even", "dword") else 0)
        ]
        if rebuild:
            with tempfile.TemporaryDirectory() as tmp:
                fixed.W = Path(tmp)
                new = build(k, sources()[k], c["pad"])
                assert new["obj"] == c["obj"] and new["binary"] == c["binary"]
                assert extract((fixed.W / tag / "program").read_bytes()) == r["obj"]
    for bad in [False, True]:
        assert (
            lean[bad]["src"] == sha(generate(v, bad)) and bool(lean[bad]["rc"]) == bad
        )
    errors = read(D / "faults.json.gz")
    assert {k for k, x in errors.items() if x["accepted"]} == {
        "correct-binding",
        "ignored-lane",
        "tail",
    }
    assert errors["swap"]["oracle"] == errors["tail"]["oracle"] == 13
    native = ext["rows"]
    for name, index, text, extn in entries():
        a = native[name]
        assert a["src"] == sha(text) and a["index"] == index
        assert a["tables"] == list(constants(a["obj"])) and a["tables"]
        assert a["obj"]["binary"] == a["build"]["bin"]
        try:
            check(a["obj"], "packed")
        except StopIteration:
            pass
        else:
            raise AssertionError("unexpected block recognition")
    assert adapt(native["AD1"]) == 65
    external = {
        k + str(i): dict(obj=r["obj"], cert=c)
        for k, r in native.items()
        for i, c in enumerate(r["tables"])
    }
    assert ext["lean"] == sha(generate(external))
    if rebuild:
        for i, src in enumerate([generate(v), generate(external)]):
            with tempfile.TemporaryDirectory() as tmp:
                f = Path(tmp) / "Proof.lean"
                f.write_text(src)
                assert (
                    sp.check_output(["lean", f], text=True)
                    == (lean[0] if i == 0 else ext)["stdout"]
                )
    print(
        len(m["cases"]),
        "linked cases,",
        len(errors),
        "controls,",
        len(native),
        "transfer cases,",
        len(external),
        "table references",
    )


if __name__ == "__main__":
    audit("build" in sys.argv)
