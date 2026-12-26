"""Secondary diagnostic for work deferred into a query by an unrestricted caller."""

from evaluate import *


def run_one(item, cpu):
    k, s = item
    d = WORK / "reuse" / k
    setup(d, "lookup")
    path = d / "bench.rs"
    path.write_text(path.read_text().replace("512, 1, 64,", "512, 128, 64,"))
    (d / "candidate.rs").write_text(s)
    b = lab.build(d, 3, cpu)
    b["graph"] = graph(d)
    b["runs"] = [lab.run(d, cpu, i, 9, [0]) for i in RES]
    write(d / "record", b)


if __name__ == "__main__":
    keys = sorted(
        set(
            r["id"]
            for r in records(DATA / "nominations.csv")
            if r["task"] == "lookup"
            and r["horizon"] == "170"
            and "error" not in outcome(r["id"])
        )
    )
    sources = read(DATA / "frozen.json.gz")
    work([(k, sources[k]) for k in keys], run_one)
    write(
        DATA / "reuse.json.gz", {k: read(WORK / "reuse" / k / "record") for k in keys}
    )
