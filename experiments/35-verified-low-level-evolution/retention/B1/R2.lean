import R1
import Edit2
namespace Pilot

theorem widthEq : width = rawNorm := by
  funext t
  by_cases h3 : (t 3).val = 0
  · by_cases h2 : (t 2).val = 0
    · by_cases h1 : (t 1).val = 0
      · by_cases h0 : (t 0).val = 0 <;> simp [width, rawNorm, h3, h2, h1, h0]
      · simp [width, rawNorm, bne_iff_ne.mpr h1, h3, h2, h1]
    · simp [width, rawNorm, bne_iff_ne.mpr h2, h3, h2]
  · simp [width, rawNorm, bne_iff_ne.mpr h3, h3]

theorem ok2 (f : Frame) (h : Admissible f) : Spec f (step width f) := by
  rw [widthEq]
  exact ok1 f h

end Pilot
