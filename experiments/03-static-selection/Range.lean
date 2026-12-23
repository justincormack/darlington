import Sparse.Proof
namespace Sparse

def visits (n s : Nat) := (n + (s - 1)) / s

theorem validRange (n s : Nat) (h : 0 < s) :
    Valid n (List.range' 0 (visits n s) s) := by
  refine ⟨List.nodup_range' s h, ?_⟩
  intro j hj
  obtain ⟨i, hi, rfl⟩ := List.mem_range'.mp hj
  unfold visits at hi
  have hx := (Nat.lt_div_iff_mul_lt h).mp hi
  rw [Nat.mul_comm] at hx
  omega

@[noinline] def fromRange (src out : Values) (i s : Nat) : Nat → Values
  | 0 => out
  | k+1 => fromRange src (out.set! i (src[i]! + 1)) (i+s) s k

@[noinline] def currentRange (out : Values) (i s : Nat) : Nat → Values
  | 0 => out
  | k+1 => currentRange (out.set! i (out[i]! + 1)) (i+s) s k

theorem fromList (src out : Values) (i s k : Nat) :
    fromRange src out i s k = writeFrom src out (List.range' i k s) := by
  induction k generalizing out i with
  | zero => rfl
  | succ k ih => rw [fromRange, List.range'_succ, writeFrom, ih]

theorem currentList (out : Values) (i s k : Nat) :
    currentRange out i s k = current out (List.range' i k s) := by
  induction k generalizing out i with
  | zero => rfl
  | succ k ih => rw [currentRange, List.range'_succ, current, ih]

theorem rangeCorrect (xs : Values) (s : Nat) (h : 0 < s) :
    currentRange xs 0 s (visits xs.size s) = fromRange xs xs 0 s (visits xs.size s) := by
  rw [currentList, fromList]
  exact equivalent xs _ (validRange _ _ h)

#print axioms rangeCorrect
end Sparse
