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

def add (x y : Triple) : Quad :=
  let p := adc (x 0) (y 0) 0
  let q := adc (x 1) (y 1) p.2
  let r := adc (x 2) (y 2) q.2
  fun i => match i.val with
    | 0 => p.1
    | 1 => q.1
    | 2 => r.1
    | _ => ⟨r.2.val, Nat.lt_of_lt_of_le r.2.isLt (by decide : 2 ≤ radix)⟩

def value3 (t : Triple) : Nat :=
  (t 0).val + radix * ((t 1).val + radix * (t 2).val)

def value4 (t : Quad) : Nat :=
  (t 0).val + radix * ((t 1).val + radix * ((t 2).val + radix * (t 3).val))

theorem add_exact (x y : Triple) : value4 (add x y) = value3 x + value3 y := by
  let p := adc (x 0) (y 0) 0
  let q := adc (x 1) (y 1) p.2
  let r := adc (x 2) (y 2) q.2
  have hp : p.1.val + radix * p.2.val = (x 0).val + (y 0).val + 0 := adc_exact _ _ 0
  have hq : q.1.val + radix * q.2.val = (x 1).val + (y 1).val + p.2.val := adc_exact _ _ _
  have hr : r.1.val + radix * r.2.val = (x 2).val + (y 2).val + q.2.val := adc_exact _ _ _
  change p.1.val + radix * (q.1.val + radix * (r.1.val + radix * r.2.val)) = _
  unfold value3
  unfold radix at *
  omega

theorem input_padded {t : Triple} {n : Nat} (h : Padded t n) : input t n = value3 t := by
  have eq (i : Fin 3) : digit t n i = (t i).val := by
    unfold digit
    split
    · rfl
    · exact (h i (by omega)).symm
  simp only [input, value3, eq]

def normalize (t : Quad) : Nat :=
  if (t 3).val ≠ 0 then 4 else
  if (t 2).val ≠ 0 then 3 else
  if (t 1).val ≠ 0 then 2 else
  if (t 0).val ≠ 0 then 1 else 0

theorem normalize_exact (t : Quad) :
    Canonical (value4 t) (normalize t) ∧ output t (normalize t) = value4 t := by
  suffices h : normalize t ≤ 4 ∧ value4 t < radix ^ normalize t ∧
      (normalize t = 0 ∨ radix ^ (normalize t - 1) ≤ value4 t) ∧
      output t (normalize t) = value4 t by
    obtain ⟨hn, hi, lo, eq⟩ := h
    refine ⟨⟨hn, fun k => ⟨fun hk => Nat.lt_of_lt_of_le hi
      (Nat.pow_le_pow_right (by decide : radix > 0) hk), ?_⟩⟩, eq⟩
    intro hk
    by_cases hz : normalize t = 0
    · omega
    have hpow := Nat.pow_le_pow_right (by decide : radix > 0)
      (i := k) (j := normalize t - 1)
    omega
  unfold normalize
  (repeat' split) <;> simp (config := { decide := true }) [output, digit, value4, radix] <;> omega

def copyPrefix (old t : Quad) (n : Nat) : Quad :=
  fun i => if i.val < n then t i else old i

def run (f : Frame) : Nat × Frame :=
  if f.a.val > 3 ∨ f.b.val > 3 ∨ f.cap.val > 4 then (255, f) else
  let t := add f.x f.y
  let n := normalize t
  if n > f.cap.val then (254, f) else
  (n, { f with out := copyPrefix f.out t n })

theorem copy_exact (old t : Quad) (n : Nat) :
    output (copyPrefix old t n) n = output t n ∧
    (∀ i : Fin 4, i.val < n → copyPrefix old t n i = t i) ∧
    (∀ i : Fin 4, n ≤ i.val → copyPrefix old t n i = old i) := by
  have hd (i : Fin 4) : digit (copyPrefix old t n) n i = digit t n i := by
    unfold digit copyPrefix
    split <;> rfl
  refine ⟨by simp only [output, hd], ?_, ?_⟩
  · exact fun i hi => ite_eq_left hi
  · exact fun i hi => ite_eq_right (Nat.not_lt.mpr hi)

theorem run_correct (f : Frame) (h : Admissible f) : Spec f (run f) := by
  unfold run
  split
  · have bad : ¬ Valid f := by unfold Valid; omega
    simp [Spec, bad]
  · have ok : Valid f := by unfold Valid; omega
    obtain ⟨hx, hy⟩ := h ok
    have exactSum : value4 (add f.x f.y) = sum f := by
      rw [add_exact, sum, input_padded hx, input_padded hy]
    obtain ⟨canon, read⟩ := normalize_exact (add f.x f.y)
    rw [exactSum] at canon read
    have fits := canon.2 f.cap.val
    dsimp only
    split
    · have full : radix ^ f.cap.val ≤ sum f := by omega
      simp [Spec, ok, Nat.not_lt.mpr full]
    · have room : sum f < radix ^ f.cap.val := by omega
      obtain ⟨copied, _, preserved⟩ := copy_exact f.out (add f.x f.y) (normalize (add f.x f.y))
      exact ⟨fun hn => (hn ok).elim, fun _ hn => (Nat.not_le.mpr room hn).elim,
        fun _ _ => ⟨canon, fits.mpr room, copied.trans read, rfl, preserved⟩⟩

#print axioms adc_exact
#print axioms add_exact
#print axioms normalize_exact
#print axioms copy_exact
#print axioms run_correct

end Pilot
