import R0
import Edit1
namespace Pilot

theorem bitAdd (x y : Triple) : bit (rawAdd x y) = rawAdd x y := by
  funext i
  unfold bit
  split
  · have hi : i = 3 := by omega
    subst i
    have hb : (rawAdd x y 3).val < 2 :=
      (adc (x 2) (y 2) (adc (x 1) (y 1) (adc (x 0) (y 0) 0).2).2).2.isLt
    split <;> apply Fin.ext <;> dsimp only <;> omega
  · rfl

theorem ok1 (f : Frame) (h : Admissible f) : Spec f (step rawNorm f) := by
  unfold step
  rw [bitAdd]
  exact ok0 f h

end Pilot
