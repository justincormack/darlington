import Std
theorem fit (n cap offset c i : Nat) (h : n ≤ cap - offset)
    (step : i + 4 ≤ n) (bound : c ≤ i) : offset + c + 4 ≤ cap := by
  omega

theorem room (n cap offset c i : Nat) (h : n ≤ cap - offset)
    (step : i + 4 ≤ n) (bound : c ≤ i) : offset + c + 4 ≤ cap := by
  exact fit n cap offset c i h step bound
