import Std

/- Pure model. The native boundary and instruction decoding remain separate. -/
namespace Models27

abbrev Word := Nat

def direct (p : Word → Bool) : List Word → List Word
  | [] => []
  | x :: xs => if p x then x :: direct p xs else direct p xs

theorem direct_spec (p : Word → Bool) (xs : List Word) :
    direct p xs = xs.filter p := by
  induction xs with
  | nil => rfl
  | cons x xs ih => cases h : p x <;> simp [direct, List.filter, ih, h]

-- Row index is the four-bit mask. Low bit represents the first word.
def permute (a b c d : Bool) (x y z w : Word) :=
  ((List.range 4).filter fun i => [a,b,c,d][i]!).map fun i => [x,y,z,w][i]!

theorem four (p : Word → Bool) (x y z w : Word) :
    permute (p x) (p y) (p z) (p w) x y z w = [x,y,z,w].filter p := by
  cases hx : p x <;> cases hy : p y <;> cases hz : p z <;> cases hw : p w <;>
    simp [permute, List.filter, hx, hy, hz, hw, show List.range 4 = [0,1,2,3] by decide]

theorem stable (p : Word → Bool) (xs ys : List Word) :
    direct p (xs ++ ys) = direct p xs ++ direct p ys := by
  simp [direct_spec]

theorem extent (p : Word → Bool) (seen : List Word) (width n : Nat)
    (room : seen.length + width ≤ n) :
    (direct p seen).length + width ≤ n := by
  rw [direct_spec]
  have h := List.length_filter_le p seen
  omega

def total (xs : List Word) := xs.sum % (2^64)

theorem combine (p : Word → Bool) (xs ys : List Word) :
    total (direct p (xs ++ ys)) = (total (direct p xs) + total (direct p ys)) % (2^64) := by
  rw [stable]
  unfold total
  rw [List.sum_append, ← Nat.add_mod]

-- Abstract scratch entry at each word boundary equals the sum of the counts
-- of all preceding words. Signed integer subtraction here precedes reduction.
theorem reuse (prior span : List Int) (left right : Int) :
    ((prior ++ span).sum + right - (prior.sum + left)) % (2^32 : Int)
       = (span.sum + right - left) % (2^32 : Int) := by
  rw [List.sum_append]
  congr 1
  omega
end Models27
