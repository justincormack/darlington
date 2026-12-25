import Spec

def forward (xs : @& Words) (fs : @& Flags) (i : Nat) (s : UInt64) (ys : Words) : Nat → Words
  | 0 => ys
  | k+1 =>
    let x := xs[i]!
    let y := if fs[i]! then x else s + x
    forward xs fs (i+1) y (ys.push y) k

def starter : Kernel := fun xs fs _ => forward xs fs 0 0 (Array.emptyWithCapacity xs.size) xs.size

theorem loop_ok (xs : Words) (fs : Flags) (i : Nat) (s : UInt64) (ys : Words)
    (k : Nat) (h : i+k = xs.size) (g : xs.size = fs.size) :
    (forward xs fs i s ys k).toList = ys.toList ++ scanList s (xs.toList.drop i) (fs.toList.drop i) := by
  induction k generalizing i s ys with
  | zero => simp [forward, List.drop_eq_nil_of_le (show xs.toList.length ≤ i by simp; omega), scanList]
  | succ k ih =>
    have a : i < xs.size := by omega
    have b : i < fs.size := by omega
    rw [forward, ih _ _ _ (by omega), List.drop_eq_getElem_cons (by simpa using a : i < xs.toList.length),
      List.drop_eq_getElem_cons (by simpa using b : i < fs.toList.length)]
    simp [scanList, getElem!_pos, a, b]

theorem starter_ok : Goal starter := by
  intro xs fs h
  simpa [starter] using loop_ok xs fs 0 0 (Array.emptyWithCapacity xs.size) xs.size (by simp) h
