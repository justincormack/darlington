import Sparse.Caller
import Sparse.Proof
open Sparse

theorem dense_valid (n : Nat) : Valid n (List.range n) :=
  ⟨List.nodup_range, fun _ h => List.mem_range.mp h⟩

theorem valid_schedule (n : Nat) (dense : Bool) :
    Valid n (if dense then List.range n else stride16 n) := by
  split
  · exact dense_valid n
  · exact stride_valid n

theorem checked_change (xs : Values) (dense : Bool) :
    let is := if dense then List.range xs.size else stride16 xs.size
    current xs is = snapshot xs is :=
  equivalent xs _ (valid_schedule _ dense)
#print axioms checked_change

@[export batch34] def batch (mode profile : UInt8) (seed : UInt64) (reps : UInt32) : IO UInt64 := do
  let n := if profile == 3 then 1024 else 32768
  let is := if profile == 2 then List.range n else stride16 n
  let caller := if profile == 1 then 2 else (1 : UInt8)
  let mut answer : UInt64 := 0
  for k in [:reps.toNat] do
    let (_, a, b) ← pipeline caller mode n (seed + k.toUInt64) is
    answer := (answer * 31 + a) * 31 + b
  return answer
