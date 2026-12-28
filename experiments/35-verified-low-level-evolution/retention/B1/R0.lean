import Base
namespace Pilot

def total (t : Quad) := (t 0).val + radix * ((t 1).val + radix * ((t 2).val + radix * (t 3).val))

theorem pdigit {t : Triple} {n} (h : Padded t n) (i : Fin 3) : digit t n i = (t i).val := by
  unfold digit
  split
  · rfl
  · exact (h i (by omega)).symm

theorem exactSum (f : Frame) (h : Admissible f) (hv : Valid f) : total (rawAdd f.x f.y) = sum f := by
  obtain ⟨hx, hy⟩ := h hv
  simp only [sum, input, pdigit hx, pdigit hy]
  let p := adc (f.x 0) (f.y 0) 0
  let q := adc (f.x 1) (f.y 1) p.2
  let r := adc (f.x 2) (f.y 2) q.2
  change p.1.val + radix * (q.1.val + radix * (r.1.val + radix * r.2.val)) = _
  have hp : p.1.val + radix * p.2.val = (f.x 0).val + (f.y 0).val + 0 := adc_exact _ _ 0
  have hq : q.1.val + radix * q.2.val = (f.x 1).val + (f.y 1).val + p.2.val := adc_exact _ _ _
  have hr : r.1.val + radix * r.2.val = (f.x 2).val + (f.y 2).val + q.2.val := adc_exact _ _ _
  simp [radix] at hp hq hr ⊢
  omega

theorem totalBound (t : Quad) : total t < radix ^ 4 := by
  unfold total
  simp [radix]
  omega

theorem normCanonical (t : Quad) : Canonical (total t) (rawNorm t) := by
  constructor
  · unfold rawNorm
    (repeat' split) <;> omega
  intro k
  by_cases hk : 4 ≤ k
  · have hb := Nat.lt_of_lt_of_le (totalBound t) (Nat.pow_le_pow_right (by decide : 0 < radix) hk)
    unfold rawNorm
    (repeat' split) <;> omega
  have hc : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 := by omega
  rcases hc with rfl|rfl|rfl|rfl <;> unfold rawNorm total <;> simp [radix] <;> (repeat' split) <;> omega

theorem copyDigit (old t : Quad) (i : Fin 4) :
    digit (rawCopy old t (rawNorm t)) (rawNorm t) i = (t i).val := by
  have hc : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega
  rcases hc with rfl|rfl|rfl|rfl <;> simp only [digit, rawCopy, rawNorm] <;>
    (repeat' split) <;> omega

theorem copyTotal (old t : Quad) : output (rawCopy old t (rawNorm t)) (rawNorm t) = total t := by
  simp only [output, copyDigit, total]

theorem validResult (f : Frame) (h : Admissible f) (hv : Valid f) :
    Canonical (sum f) (rawNorm (rawAdd f.x f.y)) := by
  rw [← exactSum f h hv]
  exact normCanonical _

theorem ok0 (f : Frame) (h : Admissible f) : Spec f (rawRun f) := by
  unfold Spec rawRun
  split
  · have hn : ¬Valid f := by unfold Valid; omega
    exact ⟨fun _ => rfl, fun hv => (hn hv).elim, fun hv => (hn hv).elim⟩
  · have hv : Valid f := by unfold Valid; omega
    have hc := validResult f h hv
    have hb := hc.2 f.cap.val
    dsimp only
    split
    · exact ⟨fun hn => (hn hv).elim, fun _ _ => rfl, fun _ hs => by omega⟩
    · refine ⟨fun hn => (hn hv).elim, fun _ hs => by omega, fun _ _ => ?_⟩
      refine ⟨hc, by dsimp; omega, (copyTotal _ _).trans (exactSum f h hv), rfl, ?_⟩
      intro i hi
      exact if_neg (Nat.not_lt.mpr hi)
end Pilot
