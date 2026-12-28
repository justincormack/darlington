theorem nextCarry (a b c : Nat) (ha : a < 2^64) (hb : b < 2^64) (hc : c ≤ 1) :
    (a+b+c)/2^64 ≤ 1 ∧ (a+b+c)%2^64 + 2^64*((a+b+c)/2^64) = a+b+c := by
  have w : (2:Nat)^64 = 18446744073709551616 := by decide
  rw [w] at *
  omega
