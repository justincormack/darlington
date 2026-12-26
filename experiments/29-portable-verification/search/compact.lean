import Std
namespace Models27
abbrev Word := Nat
def direct (p : Word → Bool) : List Word → List Word
  | [] => []
  | x :: xs => if p x then x :: direct p xs else direct p xs

def total (xs : List Word) := xs.sum % (2^64)

-- HELPERS

-- Appending the next four words. Output list equality includes count and order.
theorem delivery (p : Word → Bool) (seen row : List Word) (n : Nat)
    (_width : row.length = 4) (room : seen.length + 4 ≤ n) :
    direct p seen ++ direct p row = (seen ++ row).filter p ∧
    (direct p seen).length + 4 ≤ n ∧
    total ((seen ++ row).filter p) =
       (total (direct p seen) + total (direct p row)) % (2^64) := by
-- PROOF
#print axioms delivery
end Models27
