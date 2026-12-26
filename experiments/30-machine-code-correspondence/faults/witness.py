"""Replay paired concrete state checks without editing either process."""

import csv
import gzip
import json
import os
import subprocess
import sys
import time

from make import ROOT, WORK, OUT, digest


def plan(name, parent):
    key = f"{parent}.0"
    hint = json.loads((WORK / "hints" / key).read_text())
    k = dict(b14b0b=8, MD1=8).get(parent, 16)
    point = dict(count="header", previous="before", tail="return",
                 handoff="return").get(name, "branch")
    n = dict(previous=16, count=16, limit=16, tail=1, flags=32,
             handoff=16).get(name)
    return dict(hint=hint, parent=parent, k=k, length=n, point=point,
                args="check 301" if n else "1 436",
                steps=2 if name == "merge" else 1)


def witness(path, task):
    args = ["gdb", "--quiet", "-nx", "--batch", path, "-x", ROOT / "observe.py"]
    p = subprocess.run(args, env=dict(os.environ, PAIR30=json.dumps(task)),
                       timeout=10, text=True, capture_output=True)
    lines = [x for x in p.stdout.splitlines() if x.startswith("PAIR30 ")]
    assert p.returncode == 0 and len(lines) == 1, (path, p.stdout, p.stderr)
    return json.loads(lines[0][7:])


def compare(task, actual):
    delta = []
    xs = actual["words"]
    expected = [x for x in xs if x % 2]
    c = len(expected)
    total = sum(expected) % (1 << 64)
    hint = task["hint"]
    if task["point"] == "return":
        if actual["count"] != c:
            delta.append("count")
        if actual["out"] != expected:
            delta.append("committed")
        if actual["sum"] != total:
            delta.append("sum")
        return delta
    reg = actual["regs"]
    if task["point"] == "header":
        return ["count"] if reg["rax"] else []
    n = actual["n"]
    i = len(xs)
    if actual["out"][:c] != expected:
        delta.append("committed")
    if actual.get("preceding", 0xa7) != 0xa7:
        delta.append("preceding")
    if (actual["successor"] == hint["header"]) != (i+task["k"] <= n):
        delta.append("successor")
    role_values = {
        "zero": [0]*4, "i": i, "c": c, "input": 0, "output": 0, "input+i": i*8,
        "n": n, "n-i": n-i, "floor(n/16)*16": n//16*16, "table": hint["table"],
        "floor(n/4)*4": n//4*4, "n-4": n-4, "floor((n-i)/8)*2": (n-i)//8*2}
    for r, role in hint["roles"].items():
        if role == "sum":
            if sum(reg[r]) % (1 << 64) != total:
                delta.append("sum")
        elif reg[r] != role_values[role]:
            delta.append(r)
    if reg.get("handoff", i) != i:
        delta.append("handoff")
    return delta


def collect():
    start = time.monotonic()
    results = {}
    cache = {}
    for row in csv.DictReader((ROOT / "manifest.csv").open()):
        name, parent = row["name"], row["parent"]
        task = plan(name, parent)
        key = json.dumps(task)
        origin = WORK / "links" / f"{parent}.0"
        changed = OUT / f"{name}.0"
        assert digest(origin.read_bytes()) == row["original"]
        assert digest(changed.read_bytes()) == row["mutant"]
        if key not in cache:
            cache[key] = witness(origin, task)
        original = cache[key]
        assert not compare(task, original), (name, original)
        edited = witness(changed, task)
        assert edited["words"] == original["words"] and edited["n"] == original["n"]
        delta = compare(task, edited)
        print(name, delta, flush=True)
        assert bool(delta) == (row["classification"] != "valid")
        results[name] = dict(task=task, before=original, after=edited, delta=delta)
    print("elapsed", time.monotonic()-start, "processes", len(cache)+len(results))
    return results


def audit(rows):
    manifest = list(csv.DictReader((ROOT / "manifest.csv").read_text().splitlines()))
    observations = json.loads((ROOT / "evidence.json").read_text())
    assert set(rows) == set(observations["cases"]) == {r["name"] for r in manifest}
    assert all(rc == 0 for rc in observations["parent_results"].values())
    for r in manifest:
        name = r["name"]
        pair = rows[name]
        one, two, task = pair["before"], pair["after"], pair["task"]
        assert task["parent"] == r["parent"]
        assert one["n"] == two["n"] and one["words"] == two["words"]
        assert not compare(task, one)
        assert compare(task, two) == pair["delta"]
        assert bool(pair["delta"]) == (r["classification"] != "valid")
        if name in ("limit", "flags"):
            assert one["regs"] == two["regs"] and one["out"] == two["out"]
            assert pair["delta"] == ["successor"]
        rc = observations["cases"][name]["caller"]
        assert (rc == 0) == (r["classification"] == "valid" or name in ("limit", "flags"))
    print(len(rows), "paired witnesses checked")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Python assertions required")
    path = ROOT / "witnesses.json.gz"
    if sys.argv[1:] == ["record"]:
        data = collect()
        audit(data)
        path.write_bytes(gzip.compress(json.dumps(data, sort_keys=True).encode(), mtime=0))
    else:
        data = json.loads(gzip.decompress(path.read_bytes()))
        audit(data)
        if sys.argv[1:] != ["archive"]:
            assert collect() == data
