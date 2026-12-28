import R2
namespace Pilot

-- The first SBB gives the negative zero-test flag. The next SBB
-- adds two and subtracts the second zero-test flag, wrapping at 32 bits.
def tally (a b : Bool) : Nat :=
  let first := if a then 0 else 2^32 - 1
  (first + (if b then 2 else 1)) % (2^32)

theorem tally_eq (a b : Bool) : tally a b = a.toNat + b.toNat := by
  cases a <;> cases b <;> decide

def newNorm (t : Quad) : Nat :=
  let a := (t 3).val != 0
  let b := a || (t 2).val != 0
  let c := b || (t 1).val != 0
  let d := c || (t 0).val != 0
  tally a b + c.toNat + d.toNat

theorem newNorm_eq : newNorm = width := by
  funext t
  simp only [newNorm, width, tally_eq]

theorem open_ok (f : Frame) (h : Admissible f) : Spec f (step newNorm f) := by
  rw [newNorm_eq]
  exact ok2 f h

end Pilot
