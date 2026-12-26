"""Print paired outcomes, costs and evidence coverage from archived observations."""

from audit import *

if __name__ == "__main__":
    d = read(DATA / "reserve.json.gz")
    out = derive(d)
    for key in ["curves", "contrasts"]:
        for r in out[key]:
            if r.get("tier", "ok") != "ok":
                continue
            if r.get("cold") and "-C" not in r["key"]:
                continue
            print(
                r.get("label", r.get("key")),
                r.get("cutoff", ""),
                r.get("pick", ""),
                r["kind"],
                r["seq"],
                r["pad0"],
                r["pad32"],
                r["worst"],
            )
    print(
        "usage", d["cpu"], d["peakKiB"], d["done"] - d["start"], d["end"] - d["start"]
    )
    samples = [r[k] for r in d["measurements"] for k in ["workerRun", "refRun"]]
    print(
        "busy",
        sum(r["busy"] for r in samples),
        sum(r["elapsed"] for r in samples),
        max(r["busy"] for r in samples),
    )
    print(
        "proofs",
        [(p["t"], p["arm"], p.get("without", "")[:45]) for p in d["proofs"].values()],
    )
    print("widths", Counter(r["width"] for r in out["classes"] if r["cls"] == 0))
    for task in ["compact", "bitmap", "extend", "all"]:
        costs = [r for r in out["costs"] if task == "all" or r["key"].startswith(task)]
        print(
            task,
            {
                k: round(sum(r[k] for r in costs), 3)
                for k in [
                    "elapsed",
                    "prep",
                    "childCPU",
                    "attempts",
                    "passes",
                    "asm",
                    "ir",
                    "accepted",
                    "tested",
                    "proofMiss",
                    "Lean",
                    "LeanCPU",
                    "compile",
                    "link",
                    "public",
                    "oracle",
                    "local",
                ]
            },
        )
    for r in out["costs"]:
        print(
            *[
                r[k]
                for k in [
                    "key",
                    "firstProof",
                    "firstEdit",
                    "firstCompetitive",
                    "firstEditWin",
                    "attempts",
                    "accepted",
                    "proofMiss",
                    "passes",
                    "asm",
                ]
            ]
        )
