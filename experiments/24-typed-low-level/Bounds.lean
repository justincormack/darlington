import Std

/- A model of successful Lean 4.37.1 object-array operations.
   The ownership flag is an input to the semantics, never inferred from Array equality. -/
namespace Budget

-- k is capacity just before appending record number r + 1.
def nextK (r k : Nat) (shared : Bool) : Nat :=
  if k ≤ (if shared then 2*r else r) then 2*k+2 else k

def grow (initial : Nat) (shared : Nat → Bool) : Nat → Nat
  | 0 => initial
  | r+1 => nextK r (grow initial shared r) (shared r)

-- Old contents can be shared on the first push (e.g. a lifted constant).
theorem linearBuild (initial : Nat) (shared : Nat → Bool)
    (fresh : ∀ r, 0 < r → shared r = false) (r : Nat) :
    r ≤ grow initial shared r ∧ grow initial shared r ≤ max initial (2*r) := by
  induction r with
  | zero => simp [grow]
  | succ r ih =>
    have h : (if shared r then 2*r else r) = r := by
      by_cases hr : r = 0
      · simp [hr]
      · simp [fresh r (by omega)]
    rw [grow, nextK, h]
    split <;> omega

theorem bound (initial : Nat) (small : initial ≤ 32) (shared : Nat → Bool)
    (fresh : ∀ r, 0 < r → shared r = false) (r : Nat) :
    grow initial shared r ≤ 3*r+32 := by
  have := linearBuild initial shared fresh r
  omega

-- A second design counts exactly, then reserves once. The same assumption applies.
theorem counted (n : Nat) (shared : Nat → Bool) (fresh : ∀ r, 0 < r → shared r = false)
    (r : Nat) (h : r ≤ n) : grow n shared r = n := by
  induction r with
  | zero => rfl
  | succ r ih =>
    rw [grow, ih (by omega), nextK]
    by_cases hr : r = 0
    · simp [hr]; omega
    · simp [fresh r (by omega), show ¬n ≤ r by omega]

-- Sharing only the last push of an otherwise linear build can break the bound.
example : grow 32 (fun i => decide (i = 67)) 68 = 270 ∧ 270 > 3*68+32 := by decide

-- A trace over an array. A destructive operation preserves or reduces length.
-- It consumes its argument, leaving an exclusive result. Saving a new alias
-- between operations reintroduces sharing.
structure Op where
  live : Nat
  alias : Bool

def copies (shared : Bool) : List Op → Nat
  | [] => 0
  | op :: ops => (if shared || op.alias then op.live else 0) + copies false ops

theorem oneDetach (ops : List Op) (n : Nat) (shared : Bool)
    (legal : ∀ op ∈ ops, op.live ≤ n ∧ op.alias = false) :
    copies shared ops ≤ if shared then n else 0 := by
  induction ops generalizing shared with
  | nil => simp [copies]
  | cons op ops ih =>
    have h := legal op (by simp)
    have tail := ih false (fun o ho => legal o (by simp [ho]))
    cases shared <;> simp [copies,h.2] at * <;> omega

example : copies false [⟨5,true⟩,⟨5,true⟩] = 10 := by decide

#print axioms bound
#print axioms counted
#print axioms oneDetach
end Budget

-- Capacity cannot be recovered as an extensional function of ordinary Lean arrays.
theorem noExactCapacity (cap : Array UInt32 → Nat)
    (exactReserve : ∀ n, cap (Array.emptyWithCapacity n) = n) : False := by
  have x := exactReserve 0
  have y := exactReserve 32
  simp only [Array.emptyWithCapacity_eq] at x y
  omega

#print axioms noExactCapacity
