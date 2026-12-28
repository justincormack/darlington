import Extracted

namespace Rust35
open Pilot

def bit (b : Bool) : Fin 2 := if b then 1 else 0

/-- The low limb has no incoming carry. -/
theorem low (x y : Word) :
    ((overflow x y).1, bit (overflow x y).2) = adc x y 0 := by
  apply Prod.ext <;> apply Fin.ext
  all_goals simp [overflow, adc, bit, Fin.val_add, radix] <;> split <;> omega

/-- Two Rust overflowing additions and OR refine the mathematical step. -/
theorem step (x y : Word) (c : Bool) :
    let p := overflow x y
    let q := overflow p.1 (cast64 c)
    (q.1, bit (p.2 || q.2)) = adc x y (bit c) := by
  dsimp only
  apply Prod.ext <;> apply Fin.ext
  all_goals cases c <;> simp [overflow, adc, cast64, bit, Fin.val_add, radix] <;>
    (try split) <;> omega

theorem extend (b : Bool) (h : (bit b).val < radix) :
    (⟨(bit b).val, h⟩ : Word) = cast64 b := by cases b <;> rfl

theorem base_add (f : Frame) : Base.add35 f = add f.x f.y := by
  unfold add
  simp only [← low, ← step, extend]
  rfl

theorem edited_add (f : Frame) : Edited.add35 f = add f.x f.y := base_add f

theorem base_len (t : Quad) : (Base.len35 t).val = normalize t := by
  unfold Base.len35 normalize ne64 cast64
  dsimp only
  (repeat' split) <;> simp_all [radix] <;> rfl

theorem edited_len (t : Quad) : (Edited.len35 t).val = normalize t := by
  by_cases h3 : (t 3).val = 0 <;> by_cases h2 : (t 2).val = 0 <;>
    by_cases h1 : (t 1).val = 0 <;> by_cases h0 : (t 0).val = 0 <;>
    simp [Edited.len35, cast64, ne64, or64, Nat.or_eq_zero_iff,
      normalize, h0, h1, h2, h3, radix] <;> rfl

def Refines (f : Frame) (r : Word × Writes) : Prop :=
  result f r = run f ∧
  r.2.map (fun p => p.1.val) = if r.1.val ≤ 4 then List.range r.1.val else []

theorem base_refines (f : Frame) : Refines f (Base.sum35 f) := by
  have z : (0 : Word).val = 0 := rfl
  have a : (1 : Word).val = 1 := rfl
  have b : (2 : Word).val = 2 := rfl
  have c : (3 : Word).val = 3 := rfl
  have d : (4 : Word).val = 4 := rfl
  simp only [Refines, Base.sum35, base_add, run, gt64, decide_eq_true_eq, z, a, b, c, d]
  generalize add f.x f.y = t
  by_cases ha : f.a.val > 3
  · simp only [ha, true_or, ite_true]; exact ⟨rfl, rfl⟩
  by_cases hb : f.b.val > 3
  · simp only [ha, hb, false_or, true_or, ite_false, ite_true]; exact ⟨rfl, rfl⟩
  by_cases hc : f.cap.val > 4
  · simp only [ha, hb, hc, false_or, ite_false, ite_true]; exact ⟨rfl, rfl⟩
  simp only [ha, hb, hc, false_or, ite_false, ← base_len]
  have bound : (Base.len35 t).val ≤ 4 := (base_len t).symm ▸ (normalize_exact t).1.1
  generalize Base.len35 t = n at *
  by_cases bad : n.val > f.cap.val
  · simp only [bad, ite_true]; exact ⟨rfl, rfl⟩
  simp only [bad, ite_false]
  have cases : n.val = 0 ∨ n.val = 1 ∨ n.val = 2 ∨ n.val = 3 ∨ n.val = 4 := by omega
  rcases cases with h|h|h|h|h <;>
    simp (config := {decide := true}) [h, result, applyWrites]
  all_goals
    funext i
    have hi : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega
    rcases hi with rfl|rfl|rfl|rfl <;> rfl

theorem same_trace (f : Frame) : Edited.sum35 f = Base.sum35 f := by
  have eqlen (t : Quad) : Edited.len35 t = Base.len35 t :=
    Fin.ext ((edited_len t).trans (base_len t).symm)
  simp only [Edited.sum35, Base.sum35, eqlen, edited_add, base_add]

theorem edited_refines (f : Frame) : Refines f (Edited.sum35 f) :=
  same_trace f ▸ base_refines f

theorem base_correct (f : Frame) (h : Admissible f) : Spec f (result f (Base.sum35 f)) := by
  rw [(base_refines f).1]
  exact run_correct f h

theorem edited_correct (f : Frame) (h : Admissible f) : Spec f (result f (Edited.sum35 f)) := by
  rw [(edited_refines f).1]
  exact run_correct f h

#print axioms base_add
#print axioms edited_add
#print axioms base_len
#print axioms edited_len
#print axioms base_refines
#print axioms edited_refines
#print axioms base_correct
#print axioms edited_correct
end Rust35
