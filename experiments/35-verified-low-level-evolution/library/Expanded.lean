import Library
namespace Library35

theorem expanded (x a b c : V) :
    val (madd a (vmul x x) (madd b x c)) = val (poly x a b c) := by
  rw [poly_spec, madd_spec, mul_spec, madd_spec, Nat.add_mod_mod,
      ← Nat.add_assoc, Nat.pow_two]
  simp only [Nat.add_mod, Nat.mul_mod, Nat.mod_mod]

#print axioms expanded
end Library35
