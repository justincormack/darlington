"""Replay the same Lean argument over actual packed constants for every build."""

from blocks import *


def generate(checks, corrupt=False):
    p = ROOT.parent / "proofs"
    src = (
        (p / "models/Spec.lean").read_text()
        + "\n"
        + read(p / "data/cold-E1.json.gz")["attempts"][-1]["src"]
        + "\n"
        + (ROOT / "Transfer.lean").read_text()
    )
    src += "\n#print axioms transfer\n"
    for key, r in sorted(checks.items()):
        c = r["cert"]
        if "stores" not in c:
            continue
        width = c["stores"][0]["width"]
        raw = const(r["obj"], c["base"], 128 * width)
        values = struct.unpack("<128" + ("B" if width == 1 else "I"), raw)
        rows = [list(values[i : i + 8]) for i in range(0, 128, 8)]
        if corrupt and key == "packed-0":
            rows[1][0] ^= 1
        name = "linked_" + key.replace("-", "_")
        src += f"\n-- {r['obj']['binary']}\ndef {name} : List (List Nat) := {rows}\n"
        src += f"theorem {name}_valid : Valid {name} := by unfold Valid; decide\n#print axioms {name}_valid\n"
    return src


def audit(checks):
    out = []
    W.mkdir(parents=True, exist_ok=True)
    for bad in (False, True):
        src = generate(checks, bad)
        file = W / "Bridge.lean"
        file.write_text(src)
        start = time.monotonic()
        r = sp.run(["lean", file], capture_output=True, text=True, timeout=40)
        print(bad, r.returncode, r.stdout[:540])
        out.append(
            dict(
                bad=bad,
                src=sha(src),
                rc=r.returncode,
                seconds=time.monotonic() - start,
                stdout=r.stdout,
                stderr=r.stderr,
            )
        )
        assert bool(r.returncode) == bad
        if bad:
            assert (
                "error: Tactic `decide`" in r.stdout and "linked_packed_0" in r.stdout
            )
        else:
            report = re.findall(r"depends on axioms: \[(.*?)\]", r.stdout)
            assert len(report) == 9 and all(
                set(row.split(", ")) <= {"propext", "Quot.sound", "Classical.choice"}
                for row in report
            )
    write(D / "lean.json", out)


if __name__ == "__main__":
    audit(read(D / "checks.json.gz"))
