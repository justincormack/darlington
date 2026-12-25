"""Post-campaign diagnostic. Never revise a frozen nomination."""

from results25 import *


def diagnostic(split=False):
    label = "split" if split else "special"
    d = WORK / label
    prep(d)
    src = (
        (ROOT / "Engine.lean")
        .read_text()
        .replace("@[specialize] def go ", "@[specialize op skip] def go ")
    )
    if split:
        # Isolate the known literal from the preceding machine-size condition.
        src = src.replace(
            "@[inline] def direct",
            """@[noinline, specialize op skip] def beginScan (op : Op) (skip : Bool)
    (fs : Flags) (xs : Words) (g : xs.size = fs.size) (h : xs.size < USize.size) : Words :=
  go op skip fs (USize.ofNat xs.size) xs 0 0 (USize.toNat_ofNat_of_lt' h) g

@[inline] def direct""",
        ).replace(
            "    go op skip fs (USize.ofNat xs.size) xs 0 0 (USize.toNat_ofNat_of_lt' h) g",
            "    beginScan op skip fs xs g h",
        )
    (d / "Engine.lean").write_text(src)
    run(d, "lean", "-j1", "-o", "Engine.olean", "-c", "Engine.c", "Engine.lean")
    if split:
        (d / "Family.lean").write_text(
            (ROOT / "Family.lean")
            .read_text()
            .replace("simpa using correct op", "simpa [beginScan] using correct op")
        )
        run(d, "lean", "-j1", "-o", "Family.olean", "Family.lean")
    else:
        library(d)
    files = compile_src(d, source(U), NAMES)
    log = certify(d, U)
    graph = inspect(d, 201)
    edge = edges(d, range(201))
    runs = []
    for b in range(1, 4):
        for q in range(7):
            i = winner(ready("C", b, DEAD[q], q), b, q)
            seed = 340 + b
            for r in range(3):
                for alt in [(r + b) % 2, 1 - (r + b) % 2]:
                    fixed = [192, 193, 196, 197, 200]
                    if i not in fixed:
                        fixed.append(i)
                    row = timed(d if alt else WORK / "all", fixed, jobs(q, seed), seed, 5)
                    runs.append(dict(q=q, b=b, i=i, rep=r, alt=alt, row=row))
    write(
        DATA / (label + ".json.gz"),
        dict(files=files, log=log, clock=CLOCK, graph=graph, edges=edge, runs=runs),
    )


if __name__ == "__main__":
    diagnostic()
    diagnostic(True)
