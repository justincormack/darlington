import R0
import Edit1
namespace Pilot

theorem bit_raw (x y : Triple) : bit (rawAdd x y) = rawAdd x y := by
  let p := adc (x 0) (y 0) 0
  let q := adc (x 1) (y 1) p.2
  let r := adc (x 2) (y 2) q.2
  have hi : (rawAdd x y 3).val < 2 := r.2.isLt
  funext i
  by_cases e : i.val = 3
  · have ei : i = 3 := Fin.ext e
    subst i
    unfold bit
    rw [ite_eq_left (by decide)]
    split <;> apply Fin.ext <;> simp only <;> omega
  · exact ite_eq_right e

theorem step_raw (f : Frame) : step rawNorm f = rawRun f := by
  unfold step
  rw [bit_raw]
  rfl

theorem ok1 (f : Frame) (h : Admissible f) : Spec f (step rawNorm f) := by
  rw [step_raw]
  exact ok0 f h

end Pilot
