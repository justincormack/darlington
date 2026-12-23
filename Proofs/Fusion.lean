-- Appended to namespaced copies of the candidate definitions by scripts/suite.py.
theorem fusion (xs : List UInt64) : D.kernel xs = R.kernel xs := by
  simp [D.kernel, R.kernel, List.foldl_map, List.foldl_filter]

#print axioms fusion
