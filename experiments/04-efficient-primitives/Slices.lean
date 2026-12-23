theorem aligned_offset (p d a : Nat) (_ : 0 < a) (base : p % a = 0) :
    (p + d) % a = 0 ↔ d % a = 0 := by
  simp [Nat.add_mod p d a, base]

theorem nested (p d e a : Nat) (ha : 0 < a) (base : p % a = 0) :
    (p + d + e) % a = 0 ↔ (d + e) % a = 0 := by
  rw [Nat.add_assoc]
  exact aligned_offset _ _ _ ha base

theorem word_offset (p i : Nat) (base : p % 16 = 0) :
    (p + i*8) % 16 = 0 ↔ i % 2 = 0 := by
  rw [aligned_offset p _ 16 (by decide) base]
  omega

theorem slice_bounds (i n len : Nat) (h : i+n ≤ len) (fits : 8*len < 2^64) :
    8*i+8*n ≤ 8*len ∧ 8*i+8*n < 2^64 := by omega

#print axioms nested
#print axioms word_offset
