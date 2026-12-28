import Std

/-! Independent arithmetic model of the Experiment 35 two-limb library. -/

namespace Library35

def B : Nat := 2^64
def M : Nat := B * B
abbrev Word := Fin B

structure V where
  lo : Word
  hi : Word

def val (a : V) := a.lo.val + B * a.hi.val

theorem bound (a : V) : val a < M := by
  unfold val M B
  omega

def word (n : Nat) : Word := ⟨n % B, Nat.mod_lt _ (by decide)⟩

def vlen (a : V) : Nat :=
  if a.hi.val ≠ 0 then 2 else if a.lo.val ≠ 0 then 1 else 0

def Canonical (v n : Nat) : Prop :=
  n ≤ 2 ∧ ∀ k : Nat, n ≤ k ↔ v < B^k

theorem len_spec (a : V) : Canonical (val a) (vlen a) := by
  have h := bound a
  unfold Canonical
  constructor
  · unfold vlen
    (repeat' split) <;> omega
  intro k
  match k with
  | 0 | 1 =>
    unfold val vlen
    (repeat' split) <;> simp [B] <;> omega
  | k+2 =>
    have h2 : M ≤ B^(k+2) := by
      rw [M, ← Nat.pow_two]
      exact Nat.pow_le_pow_right (by decide) (by omega)
    unfold vlen
    (repeat' split) <;> omega

def vcmp (a b : V) : Nat :=
  if a.hi.val < b.hi.val then 0 else if b.hi.val < a.hi.val then 2 else
  if a.lo.val < b.lo.val then 0 else if b.lo.val < a.lo.val then 2 else 1

theorem cmp_spec (a b : V) :
    vcmp a b = if val a < val b then 0 else if val a = val b then 1 else 2 := by
  unfold vcmp val B
  (repeat' split) <;> omega

theorem carry_bit (x y : Word) : (x.val + y.val) / B < 2 := by
  unfold B
  omega

theorem product_high_fits (x y : Word) : x.val * y.val / B < B :=
  (Nat.div_lt_iff_lt_mul (by decide)).mpr (Nat.mul_lt_mul_of_lt_of_lt x.isLt y.isLt)

def vadd (a b : V) : V :=
  let t := a.lo.val + b.lo.val
  ⟨word t, word (t / B + a.hi.val + b.hi.val)⟩

def vsub (a b : V) : V :=
  let borrow := if a.lo.val < b.lo.val then 1 else 0
  ⟨word (B + a.lo.val - b.lo.val), word (B + a.hi.val - b.hi.val - borrow)⟩

-- Only the low-low product needs both halves.
def vmul (a b : V) : V :=
  let p := a.lo.val * b.lo.val
  let q := (a.lo.val * b.hi.val) % B
  let r := (a.hi.val * b.lo.val) % B
  ⟨word p, word ((p / B + q) % B + r)⟩

theorem add_spec (a b : V) : val (vadd a b) = (val a + val b) % M := by
  simp only [val, vadd, word, M, B]
  omega

theorem sub_spec (a b : V) : val (vsub a b) = (M + val a - val b) % M := by
  simp only [val, vsub, word, M, B]
  split <;> omega

private theorem expand (u v x y k : Nat) :
    (u + k*v) * (x + k*y) = u*x + k*(u*y + v*x) + k*k*(v*y) := by
  grind

theorem mul_spec (a b : V) : val (vmul a b) = val a * val b % M := by
  simp only [val, vmul, word, M]
  rw [expand, Nat.add_mul_mod_self_left, Nat.mod_add_mod, Nat.add_mod_mod,
    Nat.add_assoc]
  unfold B
  omega

def madd (a x b : V) := vadd (vmul a x) b

theorem madd_spec (a x b : V) :
    val (madd a x b) = (val a * val x + val b) % M := by
  rw [madd, add_spec, mul_spec, Nat.mod_add_mod]

/-- Descending coefficients, independent natural-number evaluation.
The empty sum is zero and the constant term uses exponent zero. -/
def powers (x : Nat) : List Nat → Nat
  | [] => 0
  | a :: cs => a * x ^ cs.length + powers x cs

/-- Any representation with bounded decoding and a total multiply-add law.
The accumulator stands for the coefficient immediately before the list. -/
theorem horner {α : Type} (read : α → Nat) (small : ∀ a, read a < M)
    (step : α → α → α → α)
    (law : ∀ a x b, read (step a x b) = (read a * read x + read b) % M)
    (x : α) (cs : List α) (a : α) :
    read (cs.foldl (fun t c => step t x c) a) =
      (read a * read x ^ cs.length + powers (read x) (cs.map read)) % M := by
  induction cs generalizing a with
  | nil => simp [powers, Nat.mod_eq_of_lt (small a)]
  | cons b cs ih =>
    simp only [List.foldl_cons, ih, law, List.map_cons, powers, List.length_map,
      List.length_cons, Nat.pow_succ]
    rw [← Nat.mod_add_mod, Nat.mod_mul_mod, Nat.mod_add_mod]
    congr 1
    grind

theorem horner_zero (x : V) (cs : List V) :
    val (cs.foldl (fun t c => madd t x c) ⟨word 0, word 0⟩) =
      powers (val x) (cs.map val) % M := by
  rw [horner val bound madd madd_spec]
  have hz : val ⟨word 0, word 0⟩ = 0 := by decide
  simp [hz]

def poly (x a b c : V) := madd (madd a x b) x c

theorem poly_spec (x a b c : V) :
    val (poly x a b c) = (val a * val x ^ 2 + val b * val x + val c) % M := by
  simpa [poly, powers, Nat.add_assoc] using horner val bound madd madd_spec x [b,c] a

/-- Different logical field order for intermediates. This is a value
conversion, with no assumption about the physical layout of Lean objects. -/
structure High where
  hi : Word
  lo : Word

def High.pack (v : V) : High := ⟨v.hi, v.lo⟩
def High.unpack (h : High) : V := ⟨h.lo, h.hi⟩

theorem High.roundtrip (v : V) : (High.pack v).unpack = v := rfl

def High.step (a x b : High) : High :=
  let p := High.pack (vmul a.unpack x.unpack)
  High.pack (vadd p.unpack b.unpack)

theorem High.step_spec (a x b : High) :
    val (High.step a x b).unpack = (val a.unpack * val x.unpack + val b.unpack) % M :=
  madd_spec a.unpack x.unpack b.unpack

def polyHigh (x a b c : V) :=
  let arg := High.pack x
  let acc := High.step (High.pack a) arg (High.pack b)
  (High.step acc arg (High.pack c)).unpack

theorem polyHigh_eq (x a b c : V) : polyHigh x a b c = poly x a b c := rfl

/-- The adapter takes a snapshot of the old output. Only the returned
prefix of the new output contributes to its numeric value. -/
def readPrefix (out : V) (n : Nat) :=
  (if 0 < n then out.lo.val else 0) + B * (if 1 < n then out.hi.val else 0)

def copy (old t : V) (n : Nat) : V :=
  ⟨if 0 < n then t.lo else old.lo, if 1 < n then t.hi else old.hi⟩

def finish (cap : Nat) (old t : V) : Nat × V :=
  if cap > 2 then (255, old) else
  let n := vlen t
  if n > cap then (254, old) else (n, copy old t n)

def Spec (v cap : Nat) (old : V) (r : Nat × V) : Prop :=
  (2 < cap → r = (255, old)) ∧
  (cap ≤ 2 → B ^ cap ≤ v → r = (254, old)) ∧
  (cap ≤ 2 → v < B ^ cap →
    Canonical v r.1 ∧ r.1 ≤ cap ∧ readPrefix r.2 r.1 = v ∧
    (r.1 = 0 → r.2.lo = old.lo) ∧ (r.1 ≤ 1 → r.2.hi = old.hi))

theorem copy_spec (old t : V) :
    readPrefix (copy old t (vlen t)) (vlen t) = val t := by
  unfold vlen
  (repeat' split) <;> simp_all [readPrefix, copy, val]

theorem finish_spec (cap : Nat) (old t : V) : Spec (val t) cap old (finish cap old t) := by
  have canon := len_spec t
  have fits := canon.2 cap
  unfold finish
  split
  · simp [Spec, show ¬ cap ≤ 2 by omega]
  dsimp only
  split
  · simp [Spec, show ¬ 2 < cap by omega, show ¬ val t < B ^ cap by omega]
  · refine ⟨fun h => by omega, fun _ h => by omega,
      fun _ _ => ⟨canon, by omega, copy_spec old t, ?_, ?_⟩⟩
    · exact fun h => ite_eq_right (by omega)
    · exact fun h => ite_eq_right (by omega)

theorem client_spec (cap : Nat) (old x a b c : V) :
    Spec ((val a * val x ^ 2 + val b * val x + val c) % M) cap old
      (finish cap old (poly x a b c)) := by
  rw [← poly_spec]
  exact finish_spec _ _ _

def addInto (cap : Nat) (old a b : V) := finish cap old (vadd a b)

theorem addInto_spec (cap : Nat) (old a b : V) :
    Spec ((val a + val b) % M) cap old (addInto cap old a b) := by
  rw [← add_spec]
  exact finish_spec _ _ _

/-- The old output is precisely the snapshot of the first operand. -/
theorem alias_spec (cap : Nat) (a b : V) :
    Spec ((val a + val b) % M) cap a (addInto cap a a b) :=
  addInto_spec cap a a b

#print axioms carry_bit
#print axioms product_high_fits
#print axioms len_spec
#print axioms cmp_spec
#print axioms add_spec
#print axioms sub_spec
#print axioms mul_spec
#print axioms madd_spec
#print axioms horner
#print axioms horner_zero
#print axioms High.step_spec
#print axioms polyHigh_eq
#print axioms client_spec
#print axioms alias_spec

end Library35
