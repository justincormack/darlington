"""Replay the base proof on freshly compiled variants. Includes concrete witnesses."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


root = Path(__file__).resolve().parent
source = (root / "pilot.rs").read_text()
start = source.index("    if s[3]")
end = source.index("\n}", start)
zero = "(fun _ => 0)"
one = "(fun i => if i = 0 then 1 else 0)"
mutants = [
    ("carry", "(a2 | b2) as u64", "a2 as u64",
     "3 1 4 (fun _ => 18446744073709551615) " + one, ".1"),
    ("store", "f[9] = s[0]", "f[10] = s[0]",
     "1 0 4 " + one + " " + zero, ".2.out 0"),
    ("length", source[start:end], "    4", "0 0 4 " + zero + " " + zero, ".1"),
]
lean = ["lean", "+leanprover/lean4:v4.37.1"]
for name, old, new, frame, projection in mutants:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        print(name, flush=True)
        if source.count(old) != 1:
            raise ValueError(old)
        (work / "pilot.rs").write_text(source.replace(old, new))
        for file in ["build.sh", "../pilot/Model.lean", "RustOps.lean", "Proof.lean"]:
            shutil.copy(root / file, work)

        def run(*args, **opts):
            return subprocess.run(args, cwd=work, env=dict(os.environ, LEAN_PATH=tmp),
                                  check=True, **opts)

        run("./build.sh", tmp)
        with (work / "Extracted.lean").open("w") as output:
            run("python3", root / "extract.py", tmp, stdout=output)
        run("sha256sum", "pilot.rs", "base.mir", "base.o", "Extracted.lean")
        for module in ["Model", "RustOps", "Extracted"]:
            run(*lean, "-o", module + ".olean", module + ".lean", stdout=subprocess.DEVNULL)
        proof = subprocess.run([*lean, "Proof.lean"], cwd=work, env=dict(os.environ, LEAN_PATH=tmp),
                               text=True, capture_output=True)
        errors = [line for line in proof.stdout.splitlines() if "error:" in line]
        if proof.returncode != 1 or not errors:
            raise RuntimeError(proof)
        print("Proof rejected:", errors[0], flush=True)
        (work / "Witness.lean").write_text(f"""import Extracted
open Pilot Rust35
def f : Frame := Frame.mk {frame} (fun _ => 0)
theorem admissible : Admissible f := by
  intro _
  constructor <;> intro i h <;>
    have hi : i = 0 ∨ i = 1 ∨ i = 2 := by omega
  all_goals rcases hi with rfl|rfl|rfl <;> first | rfl | contradiction
#eval ((result f (Base.sum35 f)){projection}, (run f){projection})
theorem disagree :
    (result f (Base.sum35 f)){projection} ≠ (run f){projection} := by decide
#print axioms admissible
#print axioms disagree
""")
        run(*lean, "-DwarningAsError=true", "Witness.lean")
