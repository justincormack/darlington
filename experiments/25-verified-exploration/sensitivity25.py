from results25 import *


def check_rules():
    d = WORK / "all"
    for n in [12289]:
        out = run(d, "./probe", stdin="".join(f"{i} 389 {n} 1 1 {s} 1\n" for s in [0, 1] for i in IDS))
        slots = [list(map(int, l.split())) for l in out.splitlines()]
        rows = [timed(d, IDS, [(n, 1, 1, s, 4)], 389, 7) for s in [0, 1]]
        write(DATA / "pruning.json.gz", dict(rows=rows, slots=slots))


def spread():
    base = WORK / "all"
    ids = [0, 3, 36, 39, 102, 104, 105, 192, 193, 196, 197, 200]
    results = []
    for p in [0, 16, 32, 48]:
        if p:
            d = WORK / ("pad" + str(p))
            d.mkdir(exist_ok=True)
            for f in ["Spec.c", "Start.c", "Engine.c", "Solution.c", "driver.c", "entries.h"]:
                shutil.copy(base / f, d)
            (d / "pad.c").write_text(f'__asm__(".text\\n.globl pad25\\npad25:\\n.fill {p},1,0x90");')
            shutil.copy(base / "driver.o", d)
            run(
                d,
                "leanc",
                "-O3",
                "Spec.c",
                "Start.c",
                "pad.c",
                "Engine.c",
                "Solution.c",
                "driver.o",
                "-Wl,-u,pad25",
                "-o",
                "bench",
            )
        else:
            d = base
        graph = inspect(d, 201)
        rows = [timed(d, ids, jobs(q, 223), 223, 7) for q in range(7)]
        results.append(
            dict(pad=p, graph=[graph[i] for i in ids], binary=sha((d / "bench").read_bytes()), rows=rows)
        )
    assert len({x["graph"][-4]["symbols"]["scan193"][0] % 64 for x in results}) == 4
    write(DATA / "pads.json.gz", results)
    # Fresh-process first invocation and a working set beyond the last-level cache.
    sel = [193, 196, 197, 104, 200]
    cold = [bench(base, [(i, 229, 8193, 2, 0, 0, 1)])[0] for i in sel * 5]
    large = timed(base, sel, [(1048577, 2, 0, 0, 1), (1048577, 1, 1, 1, 1)], 229, 5)
    write(DATA / "stress.json.gz", dict(cold=cold, large=large))


if __name__ == "__main__":
    check_rules()
    spread()
