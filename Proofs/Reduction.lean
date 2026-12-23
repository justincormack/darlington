theorem reduction (xs : List UInt64) : D.kernel xs = R.kernel xs ∧ A.kernel xs = R.kernel xs := by
  unfold D.kernel R.kernel A.kernel
  generalize (0 : UInt64) = acc
  induction xs generalizing acc with
  | nil => exact ⟨rfl, rfl⟩
  | cons x rest ih => exact ih (acc * 16777619 ^^^ x)

#print axioms reduction
