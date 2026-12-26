"""Validate proof archives and bind model targets to the frozen case inventory."""

import sys
from pathlib import Path

from study import BUILD, DATA, base, manifest, prior, read, session, sha

TARGETS = {
    "c0": ("c0",),
    "asm": ("c0",),
    "c1": ("c1",),
    "packed": ("packed", "c0"),
    "dword": ("encoding", "c0"),
    "even": ("predicate", "scalarEven"),
    "evenRef": ("scalarEven",),
    "strict": ("tailSafe", "scalarSafe"),
}


def source(out, key):
    raw = DATA / (key + ".json.gz")
    job = read(raw)
    checks = read(out / (key + "-checks.json.gz"))
    assert checks["binding"] == sha(raw.read_bytes())
    phase = job["job"]["phase"]
    spec = base(phase, prior(job["job"]))
    accepted = [a for a in job["attempts"] if a["ok"] and a["elapsed"] <= job["limit"]]
    assert len(accepted) == len(checks["checks"])
    for proof, check in zip(accepted, checks["checks"]):
        code = spec + "\n" + proof["src"]
        assert check["sha"] == sha(code) and check["ok"]
        assert set(check["targets"]) == set(proof["names"])
    return code, check["targets"]


def valid(record, worker, expected):
    return (
        record["worker"] == worker
        and record["obj"] == expected["obj"]
        and record["linked"] == expected["binary"]
        and tuple(record["claims"].split()) == TARGETS[expected["k"]]
    )


def bind(out):
    f = read(DATA / "manifest.json")
    assert manifest() == f
    build = read(BUILD)["cases"]
    results = []
    for arm in "IPE":
        for block in (1, 2, 3):
            k = f"{arm}{block}"
            cold, old = source(out, "cold-" + k)
            extra, new = source(out, "change-" + k)
            assert all(t == f["targets"]["cold"][n] for n, t in old.items())
            assert all(t == f["targets"]["change"][n] for n, t in new.items())
            for worker, case in build.items():
                claims = TARGETS[case["k"]]
                assert all(n in old or n in new for n in claims)
                row = {
                    "route": k,
                    "worker": worker,
                    "obj": case["obj"],
                    "linked": case["binary"],
                    "claims": " ".join(claims),
                    "cold": sha(cold),
                    "maintenance": sha(extra) if any(n in new for n in claims) else "",
                }
                assert valid(row, worker, case)
                if worker == "packed-0":
                    assert not valid(dict(row, claims="c1"), worker, case)
                    assert not valid(
                        dict(row, linked=build["packed-32"]["binary"]), worker, case
                    )
                results.append(row)
    session.table(out / "bindings.csv", results)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    if len(sys.argv) == 3:
        print(source(out, sys.argv[2])[0])
    else:
        bind(out)
