import R2
namespace Pilot

def newNorm (t : Quad) : Nat :=
  let a := (t 3).val != 0
  let b := a || (t 2).val != 0
  let c := b || (t 1).val != 0
  let d := c || (t 0).val != 0
  let mask := if a then 0 else 2^32 - 1
  let high := (mask + 2 - (!b).toNat) % 2^32
  high + c.toNat + d.toNat

theorem biased (a b : Bool) :
    ((if a then 0 else 2^32 - 1) + 2 - (!b).toNat) % 2^32 = a.toNat + b.toNat := by
  cases a <;> cases b <;> decide

theorem newEq : newNorm = width := by
  funext t
  simp only [newNorm, width, biased]

theorem open_ok (f : Frame) (h : Admissible f) : Spec f (step newNorm f) := by
  rw [newEq]
  exact ok2 f h
end Pilot
