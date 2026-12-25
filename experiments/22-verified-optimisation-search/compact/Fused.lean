import Spec

def fused (t : UInt32) (xs : Words) (capacity : Nat) : Result :=
  xs.foldl (fun a x => if x < t then (a.1.push x, a.2 + x) else a)
    ((Array.emptyWithCapacity capacity, 0) : Result)

private theorem fused_list (t : UInt32) (xs : List UInt32) (a : Words) (s : UInt32) :
    let r := xs.foldl (fun b x => if x < t then (b.1.push x, b.2 + x) else b) (a, s)
    let kept := xs.filter (fun x => decide (x < t))
    r.1.toList = a.toList ++ kept ∧ r.2 = kept.foldl (· + ·) s := by
  induction xs generalizing a s with
  | nil => simp
  | cons x xs ih =>
    by_cases h : x < t
    · simpa [h] using ih (a.push x) (s+x)
    · simpa [h] using ih a s

theorem fused_ok (capacity : UInt32 → Words → Nat) :
    Goal (fun t xs => fused t xs (capacity t xs)) := by
  intro t xs
  simpa [fused, ← Array.foldl_toList] using
    fused_list t xs.toList (Array.emptyWithCapacity (capacity t xs)) 0
