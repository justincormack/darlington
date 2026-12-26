"""Bundle provenance and observations. Leave regenerable binaries in .lake."""

from hold import *


def collect():
    runs = []
    configs = {}
    for k in CASES:
        d = root(k)
        for p in sorted((d / "samples").glob("*.json.gz")):
            runs.append(read(p))
        row = {
            n: read(d / (n + ".json"))
            for n in ["admit", "prep", "tested", "grid", "sweep", "confirm"]
            if (d / (n + ".json")).is_file()
        }
        configs[k] = row
        builds = {p.parent.name: read(p) for p in sorted(d.glob("*/build.json.gz"))}
        for name, b in builds.items():
            if "error" in b:
                continue
            path = d / name
            assert digest(path / "kernel.o") == b["obj"]
            assert (
                digest(path / ("program" if vec(CASES[k]["task"]) else "bench"))
                == b["graph"]["binary"]
            )
            if "ir" in b:
                assert digest(path / "B.bc") == b["ir"]
        write(D / "builds" / (k + ".json.gz"), builds)
    write(D / "observations.json.gz", runs)
    write(D / "routes.json.gz", configs)
    print(len(runs), "processes,", len(configs), "inputs")


if __name__ == "__main__":
    collect()
