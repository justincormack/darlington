import Spec

theorem inc {i n : USize} (h : i < n) : (i+1).toNat = i.toNat + 1 := by
  rw [USize.toNat_add, USize.toNat_one, Nat.mod_eq_of_lt]
  exact Nat.lt_of_le_of_lt (USize.lt_iff_toNat_lt.mp h) n.toNat_lt_size

def go (xs : @& Words) (n : USize) (hn : n.toNat = xs.size) (i : USize) (x : UInt32) (e : USize) (ys : Result) : Result :=
  if h : i < n then
    let y := xs.uget i (hn ▸ USize.lt_iff_toNat_lt.mp h)
    if x = y then go xs n hn (i+1) x e ys
    else go xs n hn (i+1) y i (ys.push (x,(i-e).toNat))
  else ys.push (x,(i-e).toNat)
termination_by n.toNat - i.toNat
decreasing_by all_goals rw [inc h]; have := USize.lt_iff_toNat_lt.mp h; omega

def reserve (_ : Words) : Nat := 32

def target : OldKernel := fun xs =>
  let n := xs.size.toUSize
  if hn : n.toNat = xs.size then
    if h : 0 < xs.size then go xs n hn 1 xs[0] 0 (Array.emptyWithCapacity (reserve xs))
    else #[]
  else (encode xs.toList).toArray

theorem correct (xs : Words) (n : USize) (hn : n.toNat = xs.size) (i : USize) (x : UInt32) (e : USize) (ys : Result) (he : e.toNat < i.toNat) :
    (go xs n hn i x e ys).toList = ys.toList ++ finishRuns x (i.toNat-e.toNat-1) (xs.toList.drop i.toNat) := by
  have sub : (i-e).toNat = i.toNat - e.toNat - 1 + 1 := by
    rw [USize.toNat_sub_of_le _ _ (USize.le_iff_toNat_le.mpr (by omega))]
    omega
  rw [go]
  split
  next h =>
    have hi := USize.lt_iff_toNat_lt.mp h
    have hl : i.toNat < xs.toList.length := by simpa [hn] using hi
    rw [List.drop_eq_getElem_cons hl, finishRuns]
    let y := xs.uget i (hn ▸ hi)
    by_cases hx : x = y
    · have heq : x = xs[i.toNat]'(hn ▸ hi) := hx
      have ih := correct xs n hn (i+1) x e ys (by rw [inc h]; omega)
      rw [inc h] at ih
      simpa [y,heq,sub,show i.toNat+1-e.toNat-1 = i.toNat-e.toNat-1+1 by omega] using ih
    · have heq : x ≠ xs[i.toNat]'(hn ▸ hi) := hx
      have ih := correct xs n hn (i+1) y i (ys.push (x,(i-e).toNat)) (by rw [inc h]; omega)
      rw [inc h] at ih
      simpa [y,heq,sub,show i.toNat+1-e.toNat-1 = i.toNat-e.toNat-1+1 by omega] using ih
  next h =>
    have hl : xs.toList.length ≤ i.toNat := by simpa [USize.lt_iff_toNat_lt, hn] using h
    simp [List.drop_eq_nil_of_le hl,finishRuns,sub]
termination_by n.toNat - i.toNat
decreasing_by all_goals have h : i < n := by assumption
                        rw [inc h]
                        omega

theorem answer : OldGoal target := by
  intro xs
  unfold target
  dsimp only
  split
  next hn =>
    split
    next h =>
      have hl : 0 < xs.toList.length := by simpa using h
      rw [show xs.toList = _ from List.drop_zero.symm.trans (List.drop_eq_getElem_cons hl), encode]
      simpa using correct xs _ hn 1 xs[0] 0 (Array.emptyWithCapacity (reserve xs)) (by simp)
    next h =>
      have hl : xs.toList = [] := List.eq_nil_of_length_eq_zero (by simpa using Nat.eq_zero_of_not_pos h)
      simp [hl,encode]
  next => simp
