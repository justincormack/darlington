import Proofs

private theorem simulate {α : Type} (p : α → Bool) (a : Array α) (r w k : Nat)
    (h : w ≤ r) (size : r + k = a.size) :
    pack p a r w k = copyKept p a w (a.toList.drop r) := by
  induction k generalizing a r w with
  | zero => rw [List.drop_eq_nil_of_le (by simp; omega)]; rfl
  | succ k ih =>
    have hr : r < a.size := by omega
    rw [List.drop_eq_getElem_cons (by simpa using hr), Array.getElem_toList, pack, dite_eq_left hr,
        copyKept]
    dsimp only
    split
    · rw [ih _ _ _ (by omega) (by simp; omega), Array.toList_setIfInBounds,
        List.drop_set_of_lt (by omega)]
    · apply ih _ _ _ (by omega) (by omega)

theorem answer : Goal := by
  intro α p a
  rw [target, simulate _ _ _ _ _ (by omega) (by omega), List.drop_zero,
      copy_fresh p a a (by omega), fresh_spec]
