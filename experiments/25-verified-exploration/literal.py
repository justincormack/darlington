"""Last diagnostic. Specialise the definition, retain the functional invariant."""

from results25 import *


def derive():
    src = (ROOT / "Engine.lean").read_text()
    loop = src[src.index("@[specialize] def go") : src.index("@[inline] def direct")]
    loop = (
        loop.replace("def go (op : Op) (skip : Bool)", "def fast (op : Op)")
        .replace("go op skip fs", "fast op fs")
        .replace("skip && ", "")
    )
    entry = (
        src[src.index("@[inline] def direct") :]
        .replace("def direct (op : Op) (skip : Bool)", "def lite (op : Op)")
        .replace("go op skip fs", "fast op fs")
    )
    return src + "\n" + loop + entry


EXTRA = """
theorem same (op : Op) (fs : Flags) (n : USize) (xs : Words) (i : USize) (s : UInt64)
    (h : n.toNat = xs.size) (g : xs.size = fs.size) :
    fast op fs n xs i s h g = go op true fs n xs i s h g := by
  rw [fast,go]
  split
  next a =>
    simp only [Bool.true_and]
    exact same op fs n _ (i+1) _ _ _
  next => rfl
termination_by n.toNat-i.toNat
decreasing_by
  have hi : i < n := by assumption
  rw [nextIdx hi]
  have := USize.lt_iff_toNat_lt.mp hi
  omega

theorem lite_ok {op} (v : ValidOp op) : Goal (lite op) := by
  intro xs fs g
  unfold lite
  split
  next h =>
    rw [same]
    simpa using correct op v true fs (USize.ofNat xs.size) xs 0 0 (USize.toNat_ofNat_of_lt' h) g
  next => exact starter_ok xs fs g
"""


def build_literal():
    d = WORK / "literal"
    prep(d)
    (d / "Engine.lean").write_text(derive())
    run(d, "lean", "-j1", "-o", "Engine.olean", "-c", "Engine.c", "Engine.lean")
    (d / "Family.lean").write_text((ROOT / "Family.lean").read_text() + EXTRA)
    run(d, "lean", "-j1", "-o", "Family.olean", "Family.lean")
    s = source(U)
    p = "import Solution\nimport Family\n" + "".join(bind(c) for c in U)
    for op in OPS:
        s = s.replace("direct " + op + " true", "lite " + op)
        p = p.replace("direct_ok " + op + "_ok true", "lite_ok " + op + "_ok")
    files = compile_src(d, s, NAMES)
    log = certify(d, U, p)
    graph = inspect(d, 201)
    edge = edges(d, range(201))
    runs = []
    for b, q in it.product(range(1, 4), range(7)):
        for rep in range(3):
            for alt in [(rep + b) % 2, 1 - (rep + b) % 2]:
                row = timed(
                    d if alt else WORK / "all", [192, 193, 196, 197, 200], jobs(q, 340 + b), 340 + b, 5
                )
                runs.append(dict(q=q, b=b, rep=rep, alt=alt, row=row))
    write(
        DATA / "literal.json.gz",
        dict(files=files, log=log, clock=CLOCK, graph=graph, edges=edge, runs=runs),
    )


if __name__ == "__main__":
    build_literal()
