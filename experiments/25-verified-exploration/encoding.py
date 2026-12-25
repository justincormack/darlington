from measure import *
from gen import certify

OLD = ROOT.parent / "24-typed-low-level"


def variants():
    s = read(OLD / "data/trials/3C-runs.json.gz")["attempts"][4]["src"]
    s = s.replace(
        "def reserve (lim : Nat) (xs : Words) : Nat := min xs.size (3 * (xs.size / lim) + 32)",
        "abbrev Reserve := Nat → Words → Nat",
    )
    s = s.replace("def regular :", "@[inline] def regular (reserve : Reserve) :").replace(
        "theorem regular_ok : Goal regular",
        "theorem regular_ok (reserve : Reserve) : Goal (regular reserve)",
    )
    s = (
        s.replace("def target :", "@[inline] def fast (reserve : Reserve) :")
        .replace("else regular lim xs", "else regular reserve lim xs")
        .replace(
            "theorem answer : Goal target", "theorem fast_ok (reserve : Reserve) : Goal (fast reserve)"
        )
        .replace("unfold target", "unfold fast")
        .replace("exact regular_ok lim", "exact regular_ok reserve lim")
    )
    defs = []
    proofs = []
    labels = []
    for a, b in it.product(
        ["regular", "fast"],
        [
            "32",
            "min xs.size (3 * (xs.size / lim) + 32)",
            "xs.size",
            "if xs.size >= 9 && xs[0]! != xs[1]! then xs.size else 32",
        ],
    ):
        f = f"(fun (lim : Nat) (xs : Words) => {b})"
        i = len(defs)
        defs.append(
            f"def r{i} : Kernel := {a} {f}\n@[export scan{i}] def entry{i} (l : Nat) (x : Words) := r{i} l x"
        )
        proofs.append(f"theorem p{i} : Goal r{i} := {a}_ok {f}")
        labels.append([a, b])
    return s + "\n" + "\n".join(defs), "import Solution\n" + "\n".join(proofs) + "\n", labels


def build_runs():
    d = WORK / "encoding"
    d.mkdir(exist_ok=True)
    src, proof, labels = variants()
    (d / "Solution.lean").write_text(src)
    shutil.copy(OLD / "runs/Spec.lean", d)
    for n in ["Spec", "Solution"]:
        run(d, "lean", "-j1", "-o", n + ".olean", "-c", n + ".c", n + ".lean")
    out = certify(d, [], proof, extra=[(f"r{i}", f"p{i}") for i in range(8)])
    (d / "entries.h").write_text(
        "".join(f"extern O *scan{i}(O*,O*);\n" for i in range(8))
        + "static worker workers[]={"
        + ",".join(f"scan{i}" for i in range(8))
        + "};\n"
    )
    shutil.copy(ROOT / "runs.c", d)
    run(d, "cc", "-I" + run(d, "lean", "--print-prefix").strip() + "/include", "-O3", "-c", "runs.c")
    run(d, "leanc", "-O3", "Spec.c", "Solution.c", "runs.o", "-o", "bench")
    rows = []
    for seed in [123, 323]:
        for extra in [0, 33]:
            jobs = [(16384 + seed % 17, l, h, extra, 2) for h in (0, 1) for l in (1, 7, 10000)]
            rows.append(timed(d, range(8), jobs, seed, 7, 1))
    write(
        DATA / "encoding.json.gz",
        dict(
            clock=CLOCK,
            labels=labels,
            log=out,
            rows=rows,
            src=sha(src),
            binary=sha((d / "bench").read_bytes()),
        ),
    )


if __name__ == "__main__":
    build_runs()
