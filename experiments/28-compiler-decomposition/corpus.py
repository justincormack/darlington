"""Extract exact archived revisions without using any experiment 28 measurements."""

import hashlib, gzip, json, os, math, time, random, shutil, subprocess as sp, statistics as st, sys, re, csv
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent
D = ROOT / "data"
W = ROOT.parents[1] / ".lake/e28"
W.mkdir(exist_ok=True, parents=True)
L = ROOT.parent / "26-diversity-density"
V = ROOT.parent / "27-representation-optimisation"
B = (
    Path(
        sp.check_output(["rustc", "--print", "target-libdir"], text=True).strip()
    ).parent
    / "bin"
    if shutil.which("rustc")
    else Path("/no-rustc")
)
sys.path.insert(0, str(ROOT.parent / "23-property-discovery"))
from session import read, write, sha, table, records

sys.path.insert(0, str(L))

sys.path.insert(0, str(V))


def inventory():
    cases = {}

    def add(k, t, f, archive, s, kind="rs", split="dev"):
        cases[k] = dict(
            key=k,
            task=t,
            family=f,
            archive=archive,
            src=s,
            lang=kind,
            split=split,
            sha=sha(s),
        )

    for t, f, k in [("bitmap", "scan", "b"), ("compact", "filter", "c")]:
        for name, ext in [("start.rs", "0"), ("start.ll", "ir"), ("matched.s", "asm")]:
            add(
                k + ext,
                t,
                f,
                "27/" + t + "/" + name,
                (V / t / name).read_text(),
                name.split(".")[-1],
                "anchor" if ext == "asm" else "dev",
            )
        for arm in ["HL1", "HD1"] if k == "b" else ["HL1"]:
            n = t + "-" + arm
            rows = [
                (i, a["src"])
                for i, a in enumerate(read(V / "data" / (n + ".json.gz"))["attempts"])
                if a.get("ok")
            ]
            for ix in [0, len(rows) // 2, -1] if arm == "HL1" else [0, -1]:
                i, s = rows[ix]
                if arm == "HL1":
                    add(k + {0: "1", -1: "3"}.get(ix, "2"), t, f, f"27/{n}:{i}", s)
                else:
                    add("p" + str(i), t, "prefix", f"27/{n}:{i}", s, split="new")
    for t, f, k in [
        ("lookup", "hash", "h"),
        ("pipeline", "banks", "g"),
        ("lookup", "direct", "d"),
    ]:
        split = "new" if k == "d" else "dev"
        add(
            k + "0",
            t,
            f,
            "26/" + t + "/" + f + ".rs",
            (L / t / (f + ".rs")).read_text(),
            split=split,
        )
        n = f"{t}-{f}-1"
        rows = read(L / "data" / "live" / (n + ".json.gz"))["attempts"]
        idx = int(
            next(
                r["action"]
                for r in records(L / "data/matched.csv")
                if r["family"] == f and r["route"] == "agent" and r["horizon"] == "80"
            ).split(":")[1]
        )
        for i in [0, idx] if split == "dev" else [idx]:
            add(
                k + ("1" if i == 0 else "2"),
                t,
                f,
                f"26/{n}:{i}",
                rows[i]["src"],
                split=split,
            )
        if split == "dev":
            add(
                k + "x",
                t,
                f,
                f"26/seeds-{t}:{f}",
                read(L / "data" / f"seeds-{t}.json.gz")["watched"][f + ".rs"],
                split="family",
            )
    for k, a, b in [
        ("b", "lo / 64", "lo >> 6"),
        ("c", "if word & 1 != 0", "if word % 2 == 1"),
        ("h", "idx.get(k)", "idx.get(&*k)"),
        ("g", "i % (2 * K)", "i & (2 * K - 1)"),
    ]:
        r = cases[k + "0"]
        assert a in r["src"]
        s = r["src"].replace(a, b)
        if k == "g":
            s = s.replace("i & (2 * K - 1) * 1024", "(i & (2 * K - 1)) * 1024")
        add(k + "e", r["task"], r["family"], k + "0 equivalent edit", s, split="edit")
    return cases


CASES = inventory()
DEV = [k for k, r in CASES.items() if r["split"] == "dev"]
if __name__ == "__main__":
    write(D / "corpus.json.gz", CASES)
    table(
        D / "cases.csv",
        ({k: v for k, v in r.items() if k != "src"} for r in CASES.values()),
    )
    print(DEV, len(CASES))
