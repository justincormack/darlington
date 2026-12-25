import Spec

def gather (t : UInt32) (xs : Words) (capacity : Nat) : Result :=
  let ys := xs.foldl (fun a x => if x < t then a.push x else a)
    (Array.emptyWithCapacity capacity : Words)
  (ys, ys.foldl (· + ·) 0)

private theorem gathered (t : UInt32) (xs : List UInt32) (a : Words) :
    (xs.foldl (fun b x => if x < t then b.push x else b) a).toList =
      a.toList ++ xs.filter (fun x => decide (x < t)) := by
  induction xs generalizing a with
  | nil => simp
  | cons x xs ih =>
    by_cases h : x < t <;> simp [h, ih]

theorem gather_ok (capacity : UInt32 → Words → Nat) :
    Goal (fun t xs => gather t xs (capacity t xs)) := by
  intro t xs
  simp [gather, ← Array.foldl_toList, gathered]
