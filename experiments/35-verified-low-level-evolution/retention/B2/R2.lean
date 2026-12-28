import R1
import Edit2
namespace Pilot

theorem width_eq : width = rawNorm := by
  funext t
  have test (v : Nat) : (v != 0) = (if v ≠ 0 then true else false) := by
    split
    · exact bne_iff_ne.mpr (by assumption)
    · simp_all
  unfold rawNorm
  (repeat' split) <;> simp_all [width, test]

theorem ok2 (f : Frame) (h : Admissible f) : Spec f (step width f) := by
  rw [width_eq]
  exact ok1 f h
end Pilot
