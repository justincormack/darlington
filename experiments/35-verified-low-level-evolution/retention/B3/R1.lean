import R0
import Edit1
namespace Pilot

theorem bit_rawAdd (x y : Triple) : bit (rawAdd x y) = rawAdd x y := by
  have bound : (rawAdd x y 3).val < 2 := by
    let p := adc (x 0) (y 0) 0
    let q := adc (x 1) (y 1) p.2
    exact (adc (x 2) (y 2) q.2).2.isLt
  funext i
  unfold bit
  split
  · have eq : i = 3 := Fin.ext (by assumption)
    subst i
    split <;> apply Fin.ext <;> dsimp only <;> omega
  · rfl

theorem ok1 (f : Frame) (h : Admissible f) : Spec f (step rawNorm f) := by
  unfold step
  rw [bit_rawAdd]
  exact ok0 f h

end Pilot
