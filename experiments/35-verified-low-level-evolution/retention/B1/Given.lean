import Std

/-! Experiment 35. Mathematical contract and executable fixed-width model.
The frame is a value. This module makes no statement about physical accesses. -/

namespace Pilot

def radix : Nat := 2 ^ 64
abbrev Word := Fin radix
abbrev Triple := Fin 3 → Word
abbrev Quad := Fin 4 → Word

structure Frame where
  a : Word
  b : Word
  cap : Word
  x : Triple
  y : Triple
  out : Quad

def Valid (f : Frame) : Prop :=
  f.a.val ≤ 3 ∧ f.b.val ≤ 3 ∧ f.cap.val ≤ 4

def Padded (t : Triple) (n : Nat) : Prop :=
  ∀ i : Fin 3, n ≤ i.val → (t i).val = 0

def Admissible (f : Frame) : Prop :=
  Valid f → Padded f.x f.a.val ∧ Padded f.y f.b.val

def digit {k : Nat} (t : Fin k → Word) (n : Nat) (i : Fin k) : Nat :=
  if i.val < n then (t i).val else 0

def input (t : Triple) (n : Nat) : Nat :=
  digit t n 0 + radix * (digit t n 1 + radix * digit t n 2)

def output (t : Quad) (n : Nat) : Nat :=
  digit t n 0 + radix * (digit t n 1 + radix * (digit t n 2 + radix * digit t n 3))

def sum (f : Frame) : Nat := input f.x f.a.val + input f.y f.b.val

/-- Exactly the lengths at least n suffice to encode v. This includes k = 0. -/
def Canonical (v n : Nat) : Prop :=
  n ≤ 4 ∧ ∀ k : Nat, n ≤ k ↔ v < radix ^ k

/-- The mathematical result uses only declared digits. All previous output
beyond the returned length remains part of the postcondition. -/
def Spec (f : Frame) (r : Nat × Frame) : Prop :=
  (¬ Valid f → r = (255, f)) ∧
  (Valid f → radix ^ f.cap.val ≤ sum f → r = (254, f)) ∧
  (Valid f → sum f < radix ^ f.cap.val →
    Canonical (sum f) r.1 ∧ r.1 ≤ f.cap.val ∧ output r.2.out r.1 = sum f ∧
    r.2 = { f with out := r.2.out } ∧
    ∀ i : Fin 4, r.1 ≤ i.val → r.2.out i = f.out i)

-- The implementation reads all three physical digits, propagating one carry bit.
def adc (x y : Word) (c : Fin 2) : Word × Fin 2 :=
  let s := x.val + y.val + c.val
  (⟨s % radix, Nat.mod_lt _ (by decide)⟩,
   ⟨s / radix, by
      apply (Nat.div_lt_iff_lt_mul (by decide : 0 < radix)).mpr
      unfold s
      omega⟩)

theorem adc_exact (x y : Word) (c : Fin 2) :
    (adc x y c).1.val + radix * (adc x y c).2.val = x.val + y.val + c.val :=
  Nat.mod_add_div _ _


end Pilot
