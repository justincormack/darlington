import Batch
open Sparse

private theorem pushes (steps : List Nat) (init : UInt64 × Values) (f : UInt64 → UInt64) :
    (steps.foldl (fun b _ => (f b.1, b.2.push (f b.1))) init).2.size =
      init.2.size + steps.length := by
  induction steps generalizing init with
  | nil => simp
  | cons _ _ ih => simp [ih]; omega

theorem prepared_size (n : Nat) (seed : UInt64) : (prepare n seed).size = n := by
  simp [prepare, pushes _ _ (fun b => b * 6364136223846793005 + 1442695040888963407)]

theorem batch_update (n : Nat) (seed : UInt64) (dense : Bool) :
    let is := if dense then List.range n else stride16 n
    applyUpdate 1 (prepare n seed) is = applyUpdate 0 (prepare n seed) is := by
  apply equivalent
  rw [prepared_size]
  exact valid_schedule _ _
#print axioms batch_update
