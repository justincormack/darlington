import Solution
import Reservation

-- Functional choice is valid for any result of the external observation.
theorem route_ok (useSpecial : Bool) :
    Goal (if useSpecial then target else regular) := by
  cases useSpecial
  · exact regular_ok
  · exact answer

-- When cap = 1, storage reuse needs a premise about the caller's buffer.
theorem inherited (xs : Words) (k : Nat) (budget : k ≤ 3*xs.size+32) :
    k ≤ 3*(target 1 xs).size + 32 := by
  have h := Reservation.lower target answer 1 (by decide) xs
  rw [Nat.div_one] at h
  omega

#print axioms route_ok
#print axioms inherited
