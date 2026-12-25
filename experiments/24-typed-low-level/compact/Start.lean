import Spec

def base : OldKernel := fun t xs =>
  let ys := xs.filter fun x => decide (x < t)
  (ys, ys.foldl (· + ·) 0)

theorem base_ok : OldGoal base := by
  intro t xs
  unfold base
  dsimp only
  rw [← Array.foldl_toList]
  simp

theorem inc (i n : USize) (h : i < n) : (i+1).toNat = i.toNat+1 := by
  rw [USize.toNat_add,USize.toNat_one,Nat.mod_eq_of_lt]
  exact Nat.lt_of_le_of_lt (USize.lt_iff_toNat_lt.mp h) n.toFin.isLt

theorem prefixPut (l : List UInt32) (j : Nat) (x : UInt32) (h : j < l.length) :
    (l.set j x).take (j+1) = l.take j ++ [x] := by
  rw [List.take_succ_eq_append_getElem (by simpa using h),List.take_set_of_le (Nat.le_refl _),List.getElem_set_self]

@[inline] def put (a : Words) (i j : USize) (hi : i.toNat < a.size) (hj : j.toNat < a.size) :=
  if i = j then a else a.uset j (a.uget i hi) hj

theorem put_eq (a : Words) (i j : USize) (hi : i.toNat < a.size) (hj : j.toNat < a.size) :
    put a i j hi hj = a.uset j (a.uget i hi) hj := by
  unfold put
  split
  next h => subst j; simp [Array.uset_eq_set, Array.uget, Array.set_getElem_self]
  next => rfl

def loop (t : UInt32) (n i j : USize) (a : Words) (s : UInt32)
    (hn : n.toNat = a.size) (le : j.toNat ≤ i.toNat) : Result :=
  if h : i < n then
    have hi := USize.lt_iff_toNat_lt.mp h
    have hj : j < n := USize.lt_iff_toNat_lt.mpr (by omega)
    let x := a.uget i (by omega)
    if x < t then
      let b := put a i j (by omega) (by omega)
      loop t n (i+1) (j+1) b (s+x) (by simp [b,hn,put_eq]) (by rw [inc i n h,inc j n hj]; omega)
    else loop t n (i+1) j a s hn (by rw [inc i n h]; omega)
  else (a.shrink j.toNat,s)
termination_by n.toNat - i.toNat
decreasing_by all_goals rw [inc i n h]; omega

theorem correct (t : UInt32) (n i j : USize) (a : Words) (s : UInt32)
    (hn : n.toNat = a.size) (le : j.toNat ≤ i.toNat) :
    let kept := (a.toList.drop i.toNat).filter (fun x => decide (x < t))
    let y := loop t n i j a s hn le
    y.1.toList = a.toList.take j.toNat ++ kept ∧ y.2 = kept.foldl (· + ·) s := by
  dsimp only
  rw [loop]
  by_cases h : i < n
  · have hi := USize.lt_iff_toNat_lt.mp h
    have hj : j < n := USize.lt_iff_toNat_lt.mpr (by omega)
    have h' : i.toNat < a.size := by omega
    have lt : j.toNat < a.size := by omega
    have jl : j.toNat < a.toList.length := by simpa using lt
    have ji : j.toNat < i.toNat+1 := by omega
    rw [dite_eq_left h,List.drop_eq_getElem_cons (by simpa using h' : i.toNat < a.toList.length)]
    by_cases k : a[i.toNat] < t
    · have ih := correct t n (i+1) (j+1) (a.uset j a[i.toNat] lt) (s+a[i.toNat])
        (by simp [hn]) (by rw [inc i n h,inc j n hj]; omega)
      simpa [put_eq,Array.uget,k,inc i n h,inc j n hj,Array.uset_eq_set,List.drop_set_of_lt ji,prefixPut _ _ _ jl] using ih
    · have ih := correct t n (i+1) j a s hn (by rw [inc i n h]; omega)
      simpa [put_eq,Array.uget,k,inc i n h] using ih
  · rw [dite_eq_right h,List.drop_eq_nil_of_le (by simp; rw [USize.lt_iff_toNat_lt] at h; omega)]
    simp
termination_by n.toNat - i.toNat
decreasing_by all_goals rw [inc i n h]; omega

def target : OldKernel := fun t a =>
  if h : a.size.toUSize.toNat = a.size then
    loop t a.size.toUSize 0 0 a 0 h (Nat.le_refl _)
  else base t a

theorem answer : OldGoal target := by
  intro t a
  unfold target
  split
  next h => simpa using correct t _ 0 0 a 0 h (Nat.le_refl _)
  next => exact base_ok t a
