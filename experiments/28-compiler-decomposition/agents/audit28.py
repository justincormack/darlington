"""Check archives, clocks, consensus on admissions and measurements."""

from analyse28 import *
from replay28 import candidates
from reserve import _plan
from frames28 import stack_access


def audit():
    manifest0 = read(DATA / "manifest.json")
    for name, digest in manifest0["hashes"].items():
        assert sha((EXP / name).read_bytes()) == digest
    assert manifest0["jobs"] == json.loads(json.dumps(plan()))
    ids = set()
    rlist = list(sessions())
    frozen = read(DATA / "nominations.json")
    for r in rlist:
        k = r["key"]
        assert r["thread"] and r["thread"] not in ids
        ids.add(r["thread"])
        assert set(r["changed"]) <= {"kernel.rs"}
        assert r["initial"]["kernel.rs"] == sha(r["starter"].encode())
        assert (
            r["initial"]["trial.py"]
            == manifest0["hashes"]["28-compiler-decomposition/agents/trial.py"]
        )
        assert (
            r["initial"]["bench27.py"]
            == manifest0["hashes"]["27-representation-optimisation/bench27.py"]
        )
        assert r["prompt"] == manifest0["prompts"][r["job"][0] + r["job"][1]]
        if r["job"][1] in "BC":
            assert all(
                r["initial"][path] == sha(blob.encode())
                for path, blob in read(
                    DATA / (r["job"][0] + "-evidence.json.gz")
                ).items()
            )
        else:
            assert not any(
                p in r["initial"]
                for p in (
                    "early.ll",
                    "delta.txt",
                    "trace.txt",
                    "changes.ll",
                    "notes.txt",
                )
            )
        g = r["controls"]["full"]["ns"]
        for limit, choice in zip([40, 80], frozen[k]):
            valid = {-1: r["controls"]["lean"]["ns"]}
            for i, x in enumerate(r["attempts"]):
                if x["ok"]:
                    assert times(x["rows"]) == x["ns"]
                    if x["end"] <= limit and i not in excluded.get(k, []):
                        valid[i] = x["ns"]
            loss = {i: max(v[j] / g[j] for j in range(4)) for i, v in valid.items()}
            assert (
                choice["limit"] == limit
                and min(loss, key=loss.get) == choice["pick"]
                and min(loss.values()) == choice["value"]
            )
    assert len(ids) == 18
    db0 = db()
    for name, v in _plan().items():
        assert v == db0[name]
    cases = db0["results"]
    assert cases.keys() == db0["cases"].keys()
    wanted = set()
    for k, x in cases.items():
        v = db0["cases"][k]
        assert identity(v["t"], v) == k
        if x["status"] != "ok":
            assert "error" in x
            continue
        if "obj" in v:
            assert (
                x["obj"] == v["obj"]
                and x["artifacts"]["original-0"]["bin"] == v["binary"]
            )
        for reg in REGIMES:
            for pad in PADS:
                tag = f"{reg}-{pad}"
                a = x["artifacts"][tag]
                assert a["linked"] and a["graph"] and a["size"] > 0
                for seed in SEEDS:
                    wanted.add((a["bin"], tag, seed))
    assert wanted == indexed().keys()
    for row in indexed().values():
        assert len(row["raw"]) == 44 and row["ns"] == times(row["raw"])
    for t in tasks:
        g = read(DATA / "goals.json")
        for b in range(1, 4):
            for tag in ["full", "lean"]:
                assert result(t + "/" + tag)["obj"] == g[t + str(b)][tag]["obj"]
                assert (
                    artifact(t + "/" + tag, "original", 0)["bin"]
                    == g[t + str(b)][tag]["binary"]
                )
        assert result(t + "/storage")["obj"] == result(t + "/full")["obj"]
    assert stack_access() <= 4096
    for block in range(1, 4):
        # For each four-bit mask the observed prefix must select both
        # 32-bit halves of the chosen u64s in order. Tail is unconstrained.
        g = artifact(f"compact-C{block}/80", "original", 0)
        values = b"".join(
            bytes.fromhex("".join(line.split()[1:5]))
            for line in g["constants"].splitlines() if line.strip()
            and line.strip()[0].isdigit()
        )
        assert len(values) == g["rodata"] == 128
        for m in range(16):
            expected = bytes(i for i in range(8) if m & (1 << (i // 2)))
            assert values[8*m:8*m+8].startswith(expected)
    all_public = candidates()
    replay = read(DATA / "replay.json.gz")["records"]
    assert replay.keys() == all_public.keys()
    for k, b in replay.items():
        x = all_public[k][1]
        assert b["obj"] == x["obj"] and b["binary"] == x["binary"]
    print(
        len(ids),
        "sessions",
        len(replay),
        "public rebuilds",
        len(cases),
        "independent cases",
        len(wanted),
        "timing runs",
    )


if __name__ == "__main__":
    audit()
