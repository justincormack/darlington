import Steps

theorem project_bit (x i : Nat) :
    project x i = x.testBit (i % 64) := by
  rw [project, ← Nat.testBit_zero, Nat.testBit_shiftRight, Nat.add_zero]

theorem project_xor (x y i : Nat) :
    project (x ^^^ y) i = (project x i ^^ project y i) := by
  simp only [project_bit, Nat.testBit_xor]

theorem fused_spec (n : Nat) (a b : Array UInt64) (i : Nat) :
    fused n a b i = (member n a i ^^ member n b i) := by
  by_cases h : i < n <;> simp [fused, member, h, project_bit]
