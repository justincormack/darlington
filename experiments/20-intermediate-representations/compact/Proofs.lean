import Steps

theorem fresh_spec {α : Type} (p : α → Bool) (a : Array α) :
    (fresh p a).toList = a.toList.filter p := by
  simp [fresh]

theorem written {α : Type} (dst : Array α) (w : Nat) (x : α) (h : w < dst.size) :
    (dst.setIfInBounds w x).toList.take (w+1) = dst.toList.take w ++ [x] := by
  rw [Array.toList_setIfInBounds, List.take_succ_eq_append_getElem (by simpa using h),
      List.take_set_of_le (by omega)]
  simp

theorem copy_spec {α : Type} (p : α → Bool) (dst : Array α) (w : Nat)
    (xs : List α) (h : w + xs.length ≤ dst.size) :
    (copyKept p dst w xs).toList = dst.toList.take w ++ xs.filter p := by
  induction xs generalizing dst w with
  | nil => simp [copyKept]
  | cons x xs ih =>
    simp only [List.length_cons] at h
    cases hp : p x
    · simp [copyKept, hp, ih dst w (by omega)]
    · simp only [copyKept, hp, ↓reduceIte, List.filter_cons]
      rw [ih _ _ (by simp; omega), written _ _ _ (by omega)]
      simp

theorem copy_fresh {α : Type} (p : α → Bool) (a dst : Array α) (h : a.size ≤ dst.size) :
    copyKept p dst 0 a.toList = fresh p a := by
  apply Array.toList_inj.mp
  rw [copy_spec _ _ _ _ (by simpa using h), fresh_spec]
  simp
