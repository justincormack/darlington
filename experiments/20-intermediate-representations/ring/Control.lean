import Proofs

private theorem memory (a : Array Nat) (h len : Nat) (ops : List (Option Nat)) :
    drive a h len ops = model a.size (fun j => a[j]?) h len ops := by
  induction ops generalizing a h len with
  | nil => rfl
  | cons op ops ih =>
    cases op with
    | some x =>
      rw [drive, model]
      split
      · rw [ih, Array.size_setIfInBounds]
        simp only [Array.getElem?_setIfInBounds]
        rfl
      · exact ih _ _ _
    | none =>
      rw [drive, model]
      split <;> rw [ih]

theorem answer : Goal := by
  intro c ops
  rw [target, memory, Array.size_replicate]
  exact model_spec c _ 0 [] ops (by omega) (by simp) (by simp)
