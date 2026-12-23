import Grid
open Sparse Grid

theorem preserved (out : Values) (ids : List Nat) :
    (ids.foldl change out).size = out.size := by
  induction ids generalizing out with
  | nil => rfl
  | cons i ids ih => rw [List.foldl_cons, ih, change, Array.size_set!]

-- Each entry gives a stride and whether to retain the pre-update grid.
def history (fast : Bool) (w rows : Nat) (a : Values) :
    List (Nat × Bool) → List Values
  | [] => [a]
  | (s,keep) :: more =>
    let b := if s == 0 then a else
      if fast then scan change a w s (visits w s) 0 rows
      else scan (copyChange a) a w s (visits w s) 0 rows
    let rest := history fast w rows b more
    if keep then a :: rest else rest

theorem historyCorrect (w n : Nat) (a : Values) (sz : a.size = n*w)
    (steps : List (Nat × Bool)) :
    history true w n a steps = history false w n a steps := by
  induction steps generalizing a with
  | nil => rfl
  | cons head steps ih =>
    obtain ⟨s,k⟩ := head
    by_cases h : s = 0
    · simp [history, h, ih a sz]
    · have eq := scanCorrect a w s n (by omega) sz
      have size : (scan change a w s (visits w s) 0 n).size = n*w := by
        rw [scanFold, preserved, sz]
      simp [history, h, ← eq, ih _ size]

#print axioms historyCorrect
