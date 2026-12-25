import Spec
import Bounds

namespace Reservation

theorem finish_length (limit : Nat) (hp : 0 < limit) (x : UInt32)
    (e : Nat) (xs : List UInt32) (he : e+1 ≤ limit) :
    xs.length + (e+1) ≤ (finish limit x e xs).length * limit := by
  induction xs generalizing x e with
  | nil => simpa [finish] using he
  | cons y ys ih =>
    rw [finish]
    split
    next h =>
      have := ih x (e+1) (by omega)
      rw [List.length_cons]; omega
    next =>
      have := ih y 0 hp
      rw [List.length_cons,List.length_cons,Nat.add_mul,Nat.one_mul]; omega

theorem chunk_length (limit : Nat) (hp : 0 < limit) (xs : List UInt32) :
    xs.length ≤ (chunk limit xs).length * limit := by
  cases xs with
  | nil => simp
  | cons x xs => exact finish_length limit hp x 0 xs hp

-- This fact uses the measured function's external theorem, with no cost assumptions.
theorem lower (f : Kernel) (correct : Goal f) (limit : Nat) (hp : 0 < limit) (xs : Words) :
    xs.size / limit ≤ (f limit xs).size := by
  have h := chunk_length limit hp xs.toList
  rw [← correct limit hp xs,Array.length_toList,Array.length_toList] at h
  calc
    _ ≤ ((f limit xs).size * limit) / limit := Nat.div_le_div_right h
    _ = _ := Nat.mul_div_cancel _ hp

-- A request within the budget stays within it for a single linear push chain.
theorem safe (k r : Nat) (request : k ≤ 3*r+32) (shared : Nat → Bool)
    (fresh : ∀ i, 0 < i → shared i = false) :
    Budget.grow k shared r ≤ 3*r+32 := by
  have := Budget.linearBuild k shared fresh r
  omega

-- An alternative for arbitrary estimates. Rebuild with exact reservation only on overshoot.
theorem repair (k r : Nat) (shared : Nat → Bool) (fresh : ∀ i, 0 < i → shared i = false) :
    (if k ≤ 3*r+32 then Budget.grow k shared r else Budget.grow r shared r) ≤ 3*r+32 := by
  split <;> apply safe <;> first | assumption | omega

#print axioms lower
#print axioms safe
#print axioms repair
end Reservation

theorem Reservation.ceil_lower (f : Kernel) (correct : Goal f) (limit : Nat)
    (hp : 0 < limit) (xs : Words) (hne : 0 < xs.size) :
    (xs.size - 1) / limit + 1 ≤ (f limit xs).size := by
  have h := Reservation.chunk_length limit hp xs.toList
  rw [← correct limit hp xs, Array.length_toList, Array.length_toList] at h
  apply Nat.succ_le_of_lt
  exact (Nat.div_lt_iff_lt_mul hp).mpr (by omega)
