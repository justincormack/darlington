import Steps

theorem slot_bound (c h i : Nat) (hh : h < c) (hi : i < c) :
    slot c h i < c := by
  unfold slot; split <;> omega

theorem slot_ne (c h i j : Nat) (hi : i < j) (hj : j < c) :
    slot c h j ≠ slot c h i := by
  unfold slot; (repeat' split) <;> omega

theorem slot_next (c h i : Nat) (_hh : h < c) (hi : i+1 < c) :
    slot c (advance c h) i = slot c h (i+1) := by
  unfold slot advance; (repeat' split) <;> omega

theorem model_spec (c : Nat) (m : Nat → Option Nat) (h : Nat) (q : List Nat)
    (ops : List (Option Nat)) (head : h < c ∨ c = 0) (size : q.length ≤ c)
    (live : ∀ i, i < q.length → m (slot c h i) = q[i]?) :
    model c m h q.length ops = fifo c q ops := by
  induction ops generalizing m h q with
  | nil => rfl
  | cons op ops ih =>
    cases op with
    | some x =>
      rw [model, fifo]
      split
      · rename_i has
        have hh : h < c := by omega
        have res := ih (store c m (slot c h q.length) x) h (q ++ [x]) head
          (by simp; omega) (by
            intro i hi
            simp only [List.length_append, List.length_cons, List.length_nil] at hi
            by_cases less : i < q.length
            · rw [List.getElem?_append_left less, store, ite_eq_right (slot_ne c h i q.length less has)]
              exact live i less
            · have e : i = q.length := by omega
              subst i
              simp [store, slot_bound c h q.length hh has])
        simpa using res
      · exact ih m h q head size live
    | none =>
      cases q with
      | nil => simpa [model, fifo] using congrArg (List.cons none) (ih m h [] head size live)
      | cons y ys =>
        simp only [List.length_cons] at size
        have hh : h < c := by omega
        have front := live 0 (by simp)
        simp [slot, hh] at front
        simp only [model, List.length_cons, Nat.succ_ne_zero, ↓reduceIte, front, fifo,
          List.head?_cons, List.tail_cons, Nat.add_sub_cancel]
        congr 1
        apply ih _ _ _ (by unfold advance; split <;> omega) (by omega)
        intro i hi
        rw [slot_next _ _ _ hh (by omega)]
        exact live (i+1) (by simp [hi])
