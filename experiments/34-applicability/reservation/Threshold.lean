import Reservation

-- This applies to the 64-slot push chain only. An empty-input bypass needs no chain.
theorem threshold (r : Nat) (s : Nat → Bool) (fresh : ∀ i, 0 < i → s i = false) :
    Budget.grow 64 s r ≤ 3*r+32 ↔ 11 ≤ r := by
  have lo : 64 ≤ Budget.grow 64 s r := by
    clear fresh
    induction r with
    | zero => simp [Budget.grow]
    | succ r ih => simp only [Budget.grow,Budget.nextK]; split <;> split <;> omega
  have := Budget.linearBuild 64 s fresh r
  omega

theorem enough (f : Kernel) (good : Goal f) (lim : Nat) (hp : 0 < lim) (xs : Words)
    (long : 10*lim < xs.size) (s : Nat → Bool) (fresh : ∀ i, 0 < i → s i = false) :
    Budget.grow 64 s (f lim xs).size ≤ 3*(f lim xs).size + 32 := by
  apply (threshold _ _ fresh).mpr
  have h := Reservation.ceil_lower f good lim hp xs (by omega)
  have h' : 10 ≤ (xs.size - 1) / lim := (Nat.le_div_iff_mul_le hp).mpr (by omega)
  omega

#print axioms threshold
#print axioms enough
