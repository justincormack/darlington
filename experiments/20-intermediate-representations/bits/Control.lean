import Proofs

private theorem low (x : Nat) : (x &&& 1) = x % 2 :=
  Nat.and_two_pow_sub_one_eq_mod x 1

private theorem off (i : Nat) : (UInt64.ofNat i).toNat % 64 = i % 64 := by
  change i % (2^64) % 64 = _
  omega

theorem answer : Goal := by
  intro n a b i
  rw [← fused_spec, target, fused]
  dsimp only
  split
  · have hj : i >>> 6 = i / 64 := Nat.shiftRight_eq_div_pow _ _
    apply Bool.eq_iff_iff.mpr
    rw [hj, project, beq_iff_eq, decide_eq_true_eq, ← UInt64.toNat_inj, UInt64.toNat_and,
        UInt64.toNat_shiftRight, UInt64.toNat_xor, off]
    change ((_ &&& 1) = 1) ↔ _
    rw [low]
  · rfl
