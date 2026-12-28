import R1
import Edit2
namespace Pilot

theorem width_eq : width = rawNorm := by
  funext t
  unfold rawNorm
  (repeat' split) <;> first | (rename_i h; unfold width; rw [bne_iff_ne.mpr h]; simp_all) | simp_all [width]


theorem ok2 (f : Frame) (h : Admissible f) : Spec f (step width f) := by
  rw [width_eq]
  exact ok1 f h

end Pilot
