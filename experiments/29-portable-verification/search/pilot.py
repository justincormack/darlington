from pathlib import Path
from reuse import helpers

root = Path(__file__).resolve().parent
work = root.parents[2] / ".lake/e29-search"
bodies = {
    "compact": """refine ⟨?_, extent p seen 4 n room, ?_⟩
· rw [← stable, direct_spec]
· rw [← direct_spec, combine]""",
    "bitmap": """rw [reuse]
apply Int.emod_eq_of_lt low
omega""",
}


def filled(t):
    src = (root.parents[1] / "27-representation-optimisation/Models27.lean").read_text()
    return (root / (t + ".lean")).read_text().replace(
        "-- HELPERS", helpers(t, src)
    ).replace("-- PROOF", "  " + bodies[t].replace("\n", "\n  ")) + (
        root / (t + ".eval")
    ).read_text()


if __name__ == "__main__":
    for t in bodies:
        (work / (t + ".lean")).write_text(filled(t))
