from pathlib import Path
import sys,time,tempfile,os
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'23-property-discovery'))
import session
session.WORK=root.parents[2]/'.lake/e29-proofs'
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 (d/'Pilot.lean').write_text((root/'models/PilotSpec.lean').read_text()+"""
theorem scalar (seen : List Word) (x n : Nat) (room : seen.length + 1 ≤ n) :
    Step oddWord seen [x] (conditional oddWord x) (conditional oddWord x).length n := by
  sorry

theorem packed (seen : List Word) (x y z w n : Nat) (room : seen.length + 4 ≤ n) :
    Step oddWord seen [x,y,z,w] (pack bytes oddWord x y z w) 4 n := by
  sorry
""")
 r=session.session(d,'proof-pilot',"""Timed Lean 4.37.1 study pilot. Use supplied folder only, no network/outside source/delegation. Finish both proofs in Pilot.lean via ordinary tactics. No changing definitions or theorem statements, sorry, native_decide, axiom, unsafe, metaprogramming. Add reusable lemmas as desired. Run lean -j1 Pilot.lean after edits. Budget 105 seconds from launch incl tools; check python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'. Work quickly.""",0,105,['Pilot.lean'])
 session.write(root/'data/pilot.json.gz',r)
 print(r['thread'],r['elapsed'],r['status'],len(r['commands']))
