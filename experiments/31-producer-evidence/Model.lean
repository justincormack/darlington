import Bitmap

namespace Model31
open Bitmap29

-- One word per contribution. Sum over i contributions in the mathematical integers.
def total (ys : List W) (i : Nat) : Int := (counts (ys.take i)).sum

@[simp] theorem start (ys : List W) : total ys 0 = 0 := by
  simp [total, counts]

theorem step (ys : List W) (i : Nat) (h : i < ys.length) :
    total ys (i+1) - total ys i = ones ys[i] := by
  unfold total counts
  rw [List.take_succ_eq_append_getElem h, List.map_append, List.sum_append]
  simp
  omega

-- The accumulated sum can be distributed over multiple locations.
theorem block (ys : List W) (i k : Nat) (s : List Int)
    (inv : s.sum = total ys i) :
    (s ++ counts ((ys.drop i).take k)).sum = total ys (i+k) := by
  rw [List.sum_append, inv]
  simp [total, counts, List.take_add]

theorem bounds (ys : List W) (i : Nat) :
    0 ≤ total ys i ∧ total ys i ≤ 64 * (i : Int) := by
  rw [total, full_words]
  have bound := List.count_le_length (l:=bits (ys.take i)) (a:=true)
  rw [bit_length, List.length_take] at bound
  omega

theorem span (ys : List W) (i k : Nat) :
    0 ≤ total ys (i+k) - total ys i ∧ total ys (i+k) - total ys i ≤ 64 * (k : Int) := by
  have eq : total ys (i+k) = total ys i + total (ys.drop i) k := by
    unfold total counts
    rw [List.take_add, List.map_append, List.sum_append]
  have := bounds (ys.drop i) k
  omega

theorem contribution (w : W) : 0 ≤ ones w ∧ ones w ≤ 64 := by
  have bound := List.count_le_length (l:=List.ofFn w) (a:=true)
  rw [List.length_ofFn] at bound
  unfold ones
  omega

-- Pair 0 compares word 0 to word 1. There is no implicit first word.
def changes (x y : W) : W := fun bit => Bool.xor (x bit) (y bit)
def pairs (xs : List W) : List W := List.zipWith changes xs xs.tail

theorem pairCount (xs : List W) : (pairs xs).length = xs.length - 1 := by
  rw [pairs, List.length_zipWith, List.length_tail]
  omega

theorem pairStep (xs : List W) (i : Nat) (h : i+1 < xs.length) :
    total (pairs xs) (i+1) - total (pairs xs) i =
      ones (changes xs[i] xs[i+1]) := by
  rw [step _ _ (by rw [pairCount]; omega)]
  simp [pairs, List.getElem_zipWith]

theorem pairTotal (xs : List W) :
    total (pairs xs) (xs.length-1) =
      ((bits (List.zipWith changes xs xs.tail)).count true : Int) := by
  rw [total, ← pairCount xs, List.take_length, full_words]
  rfl

theorem pairFits (xs : List W) (n : xs.length ≤ 131072)
    (i : Nat) (ok : i ≤ xs.length-1) :
    0 ≤ total (pairs xs) i ∧ total (pairs xs) i < 2^64 := by
  have := bounds (pairs xs) i
  omega

-- The index includes slot zero even on the empty input.
theorem bitmapSlot (xs : List W) (n : xs.length ≤ 8192)
    (i : Nat) (ok : i ≤ xs.length) :
    (build xs)[i]? = some (total xs i) ∧
    total xs i = ((bits (xs.take i)).count true : Int) ∧
    0 ≤ total xs i ∧ total xs i < 2^32 := by
  have range := fits xs n i ok
  rw [entry xs i ok] at range
  exact ⟨construction xs i ok, full_words _, range⟩

#print axioms start
#print axioms step
#print axioms block
#print axioms bounds
#print axioms span
#print axioms contribution
#print axioms pairCount
#print axioms pairStep
#print axioms pairTotal
#print axioms pairFits
#print axioms bitmapSlot
end Model31
