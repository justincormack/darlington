import Std

-- The first entry is guarded by n >= 8. Clearing the last bit after
-- increment gives twice the quotient by 2.
theorem setup (n : Nat) (h : 8 ≤ n) :
    2 * (((n - 4) / 4 + 1) / 2) = 2 * (n / 8) := by omega

-- R10 counts four-word groups remaining in complete eight-word blocks.
theorem advance (n i : Nat) (h : i + 8 ≤ n) :
    let r := 2 * ((n - i) / 8)
    2 ≤ r ∧ r - 2 = 2 * ((n - (i + 8)) / 8) ∧
    (r - 2 ≠ 0 ↔ i + 16 ≤ n) := by
  dsimp
  omega

#print axioms setup
#print axioms advance
