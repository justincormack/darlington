import Base
namespace Pilot

theorem exact_total (f : Frame) (h : Admissible f) (v : Valid f) :
    value4 (rawAdd f.x f.y) = sum f := by
  rw [sum, input_padded (h v).1, input_padded (h v).2]
  exact add_exact _ _

def checked (f : Frame) (t : Quad) (n : Nat) : Nat × Frame :=
  if n > f.cap.val then (254, f) else
  (n, { f with out := rawCopy f.out t n })

theorem checked_spec (f : Frame) (t : Quad) (n : Nat) (r : Nat × Frame)
    (bad : ¬ Valid f → r = (255, f))
    (good : Valid f → r = checked f t n ∧ Canonical (sum f) n ∧ output t n = sum f) :
    Spec f r := by
  refine ⟨bad, ?_, ?_⟩
  · intro v over
    obtain ⟨eq, can, _⟩ := good v
    have gt : n > f.cap.val := Nat.lt_of_not_ge (fun le =>
      Nat.not_lt.mpr over ((can.2 _).mp le))
    rw [eq, checked, if_pos gt]
  · intro v fits
    obtain ⟨eq, can, out⟩ := good v
    have le := (can.2 _).mpr fits
    rw [eq, checked, if_neg (Nat.not_lt.mpr le)]
    have cp := copy_exact f.out t n
    exact ⟨can, le, cp.1.trans out, rfl, cp.2.2⟩

theorem ok0 (f : Frame) (h : Admissible f) : Spec f (rawRun f) := by
  apply checked_spec f (rawAdd f.x f.y) (rawNorm (rawAdd f.x f.y))
  · intro b
    unfold Valid at b
    rw [rawRun, if_pos (by omega)]
  · intro v
    refine ⟨?_, ?_⟩
    · unfold Valid at v
      rw [rawRun, if_neg (by omega)]
      rfl
    · rw [← exact_total f h v]
      exact normalize_exact _
end Pilot
