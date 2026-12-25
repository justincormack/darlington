from gen import *
from measure import *

U = list(it.product(OPS, CAP, range(1, 13))) + list(it.product(OPS, ["write", "skip"], [1]))


def split(c):
    op, s, k = c
    if op == "mask" and s in ("reuse", "write", "skip"):
        return "inplace-mask"
    if op == "post" and s in ("half", "zero") and k > 1:
        return "reduced-post"
    return "parameter" if k == 7 else "development"


def build():
    d = WORK / "all"
    engine(d)
    library(d)
    assert len(U) == len(set(U)) == 200
    t = time.monotonic()
    cs = source(U)
    generation = time.monotonic() - t
    files = compile_src(d, cs, list(map(name, U)) + ["starter"])
    write(DATA / "build.json", dict(files=files, clock=CLOCK, generation=generation, tool=TOOL))
    print("built", CLOCK[-1], flush=True)
    for label in ["development", "inplace-mask", "reduced-post", "parameter", "all"]:
        subset = [c for c in U if label == "all" or split(c) == label]
        out = certify(d, subset)
        write(
            DATA / ("cert-" + label + ".json.gz"),
            dict(
                proof=(d / "Proof.lean").read_text(),
                checker=(d / "Check.lean").read_text(),
                log=out,
                clock=CLOCK[-2:],
            ),
        )
        print(label, len(subset), CLOCK[-2]["wall"], CLOCK[-1]["wall"], flush=True)
    edge = edges(d, range(len(U) + 1))
    train = timed(d, range(len(U) + 1), PILOT[:3], 101, 3)
    write(DATA / "cohort-training.json.gz", dict(edge=edge, row=train, clock=CLOCK[-2:]))


if __name__ == "__main__":
    build()
