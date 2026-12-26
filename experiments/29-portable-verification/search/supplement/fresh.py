"""New E1 sensitivity runs. Read-only access to the original experiment."""

import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
import study
from nominate import *
from trial import theorem

E = ROOT.parent / "proofs"
src = read(E / "data/cold-E1.json.gz")["watched"]["Work.lean"]
spec = (E / "models/Spec.lean").read_text()
library = (
    spec[spec.index("def Step") : spec.index("def conditional")]
    + src[: src.index("theorem conditional_block")]
)


def replacement(t, ignored):
    assert t == "compact"
    return library


def goal():
    return (ROOT / "compact.lean").read_text().replace("-- HELPERS", library) + (
        ROOT / "compact.eval"
    ).read_text()


def check():
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        d = Path(tmp)
        study.helpers = replacement
        setup = packet(d, "compact", "C", 1, 5)
        assert (d / "Goal.lean").read_text() == goal()
        print(
            setup,
            theorem(
                d,
                """have b : Block p row (direct p row) 4 := by
  rw [direct_filter_eq]
  exact ⟨rfl, by simpa [_width] using List.length_filter_le p row, by omega⟩
have st := block_step b (seen:=seen) (n:=n) (by rw [_width]; exact room)
exact ⟨st.1, st.2.2.2.2, st.2.2.1.symm⟩""",
            )[0],
        )


if __name__ == "__main__" and sys.argv[1] == "check":
    check()


def jobs():
    rng = random.Random(295098)
    return [("compact", "C", n, c) for n, c in zip([1, 2, 3], rng.sample(cpus, 3))]


def launch_e1(job):
    study.helpers = replacement
    study.DATA = D
    study.name = lambda t, a, b, c: "fresh-" + str(b)
    study.launch(job)


if __name__ == "__main__" and sys.argv[1] == "run":
    assert json.loads(json.dumps(manifest())) == read(DATA / "manifest.json")
    assert read(D / "pilot.json") == read(DATA / "pilot.json")
    with pool.ProcessPoolExecutor(3) as ex:
        list(ex.map(launch_e1, jobs()))
