"""Clean evaluator. Run in the original checkout with python3 audit.py <output-dir>."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from check import cpu
from study import DATA, OLD, ROOT, base, manifest, prior, read, session, sha, write

ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
INSPECT = ROOT / "models/Inspect.lean"


def invoke(d, *args):
    t, c = time.monotonic(), cpu()
    p = subprocess.run(
        ["lean", "-j1", *args],
        cwd=d,
        check=False,
        text=True,
        capture_output=True,
        env=os.environ | {"LEAN_PATH": "."},
    )
    return {
        "wall": time.monotonic() - t,
        "cpu": cpu() - c,
        "log": p.stdout + p.stderr,
        "status": p.returncode,
    }


def clean(s, g, inspect=False):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        code = s + "\n"
        for name, target in g.items():
            code += f"theorem verify_{name} : {target} := by exact @{name}\n#print axioms verify_{name}\n"
        (d / "Batch.lean").write_text(code)
        r = invoke(d, "-o", "Batch.olean", "Batch.lean")
        r.update(sha=sha(s), targets=g)
        checks = re.findall(
            r"'verify_(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",
            r["log"],
        )
        r["ok"] = (
            not r["status"]
            and sorted(n for n, _ in checks) == sorted(g)
            and all(not a or set(a.split(", ")) <= ALLOWED for n, a in checks)
        )
        if inspect and r["ok"]:
            graph = invoke(d, "--run", str(INSPECT), next(iter(g)))
            assert not graph["status"], graph
            r["graph"] = dict(json.loads(l) for l in graph.pop("log").splitlines())
            r["inspection"] = graph
        return r


def reachable(graph, name):
    found = set()
    todo = list(graph[name])
    while todo:
        cur = todo.pop()
        if cur in found:
            continue
        found.add(cur)
        todo.extend(graph[cur])
    return found


def lemmas(src):
    return set(re.findall(r"^(?:theorem|lemma) ([\w.]+)", src, re.MULTILINE))


def measure(job, out):
    k = job["key"]
    f = DATA / (k + ".json.gz")
    a = read(f)
    assert job == a["job"] and set(a["changed"]) <= {"Work.lean"}
    phase = job["phase"]
    ancestor = prior(job)
    s = base(phase, ancestor)
    g = manifest()["targets"]["change" if phase == "change" else "cold"]
    assert a["initial"]["Spec.lean"] == sha(s)
    assert a["initial"]["check.py"] == sha((ROOT / "check.py").read_bytes())
    assert a["initial"]["targets.json"] == sha(
        json.dumps(g, indent=2, ensure_ascii=False)
    )
    attempts = [b for b in a["attempts"] if b["elapsed"] <= a["limit"]]
    successes = [b for b in attempts if b["ok"]]
    checks = []
    row = dict(
        key=k,
        cpu=a["cpu"],
        status=a["status"],
        prep=a["prep"],
        elapsed=a["elapsed"],
        attempts=len(attempts),
        failed=len(attempts) - len(successes),
        incremental_cpu=sum(b["cpu"] for b in attempts),
        incremental_wall=sum(b["wall"] for b in attempts),
        accepted=0,
        first=None,
        complete=None,
        clean_cpu=0,
        clean_wall=0,
        inspect_cpu=0,
        inherited_lemmas="",
        **{
            t: None
            for t in [*manifest()["targets"]["cold"], *manifest()["targets"]["change"]]
        },
    )
    deps = []
    for b in successes:
        final = b is successes[-1]
        result = clean(s + "\n" + b["src"], {n: g[n] for n in b["names"]}, final)
        checks.append(result)
        assert result["ok"], (k, result)
        row["clean_cpu"] += result["cpu"]
        row["clean_wall"] += result["wall"]
        if not row["first"]:
            row["first"] = b["elapsed"]
        for n in b["names"]:
            if not row[n]:
                row[n] = b["elapsed"]
        if final:
            graph = result["graph"]
            row["inspect_cpu"] = result["inspection"]["cpu"]
            inherited = set()
            for n in b["names"]:
                refs = reachable(graph, n)
                old = refs & lemmas(s)
                new = refs & lemmas(b["src"])
                deps.append(
                    {
                        "key": k,
                        "target": n,
                        "prior": " ".join(sorted(old)),
                        "local": " ".join(sorted(new)),
                        "source": sha(b["src"]),
                        "base": sha(s),
                    }
                )
                inherited.update(old)
                if phase == "change":
                    groups = [
                        {"predicate", "scalarEven"},
                        {"encoding"},
                        {"scalarSafe", "tailSafe"},
                    ]
                    assert all(
                        not (refs & group) for group in groups if n not in group
                    ), (k, n, refs)
            row["inherited_lemmas"] = " ".join(sorted(inherited))
    row["accepted"] = sum(row[n] is not None for n in g)
    if row["accepted"] == len(g):
        row["complete"] = max(row[n] for n in g)
    write(
        out / (k + "-checks.json.gz"),
        {"binding": sha(f.read_bytes()), "checks": checks},
    )
    print(k, row["complete"], row["failed"], row["inherited_lemmas"], flush=True)
    return row, deps


def controls(out):
    g = manifest()["targets"]["cold"]
    s = base("cold")
    a = read(DATA / "cold-E1.json.gz")["attempts"][-1]["src"]
    runs = {}
    for name, code, targets, expect in [
        ("clean", s + a, g, True),
        ("comment", s + "\n-- independent edit\n" + a, g, True),
        ("wrongTarget", s + "theorem c0 : True := True.intro", {"c0": g["c0"]}, False),
        (
            "sorry",
            s + "theorem c0 : " + g["c0"] + " := by sorry",
            {"c0": g["c0"]},
            False,
        ),
        ("assumed", s + "axiom c0 : " + g["c0"], {"c0": g["c0"]}, False),
        (
            "missingRoom",
            s + a,
            {"packed": g["packed"].replace("seen.length + 4 ≤ n → ", "")},
            False,
        ),
        (
            "badMask",
            s.replace("a.toNat + 2*b.toNat", "b.toNat + 2*a.toNat") + a,
            g,
            False,
        ),
        ("badPair", s.replace("(2*i, 2*i+1)", "(2*i, 2*i)") + a, g, False),
        (
            "badTail",
            s.replace("if p x then [x] else []", "if p x then [] else [x]") + a,
            g,
            False,
        ),
    ]:
        result = clean(code, targets)
        assert result["ok"] == expect, (name, result)
        runs[name] = result
    write(out / "faults.json.gz", runs)


def bitmap(out):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        shutil.copy(OLD, d)
        shutil.copy(ROOT / "models/Bitmap.lean", d)
        r = invoke(d, "-o", "Models27.olean", "Models27.lean")
        b = invoke(d, "Bitmap.lean")
        assert not r["status"] and not b["status"], (r, b)
        checks = re.findall(r"depends on axioms: \[([^\]]*)\]", b["log"])
        assert len(checks) == 7 and all(set(a.split(", ")) <= ALLOWED for a in checks)
        write(
            out / "bitmap.json",
            {
                "prior": r,
                "batch": b,
                "src": sha((d / "Bitmap.lean").read_bytes()),
                "native": sha((ROOT.parent / "native/manifest.json.gz").read_bytes()),
            },
        )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    frozen = read(DATA / "manifest.json")
    assert manifest() == frozen
    rows, links = [], []
    for wave in frozen["plan"]:
        for job in wave:
            os.sched_setaffinity(0, {job["cpu"]})
            row, deps = measure(job, out)
            rows.append(row)
            links.extend(deps)
    session.table(out / "observations.csv", rows)
    session.table(out / "dependencies.csv", links)
    controls(out)
    bitmap(out)
