import Std

-- Same definitions as Models27. No native memory in this model.
abbrev Word := Nat

def direct (p : Word → Bool) : List Word → List Word
  | [] => []
  | x :: xs => if p x then x :: direct p xs else direct p xs

def total (xs : List Word) := xs.sum % (2^64)

def oddWord (x : Word) : Bool := x % 2 == 1

-- At entry, direct p seen is committed, capacity n. Emit kept,
-- writing width consecutive slots at the old cursor, advancing by kept.length.
def Step (p : Word → Bool) (seen xs kept : List Word) (width n : Nat) : Prop :=
  direct p seen ++ kept = (seen ++ xs).filter p ∧
  (direct p seen).length + kept.length = ((seen ++ xs).filter p).length ∧
  (total (direct p seen) + total kept) % (2^64) = total ((seen ++ xs).filter p) ∧
  kept.length ≤ width ∧ (direct p seen).length + width ≤ n

def conditional (p : Word → Bool) (x : Word) := if p x then [x] else []
def overwrite (p : Word → Bool) (x : Word) := [x].take (if p x then 1 else 0)

-- First word at low bit. Each retained word uses two adjacent dwords.
def permute (a b c d : Bool) (x y z w : Word) :=
  ((List.range 4).filter fun i => [a,b,c,d][i]!).map fun i => [x,y,z,w][i]!

def mask (a b c d : Bool) := a.toNat + 2*b.toNat + 4*c.toNat + 8*d.toNat
def indices (m : Nat) :=
  ((List.range 4).filter fun i => m.testBit i).map fun i => (2*i, 2*i+1)
def bytes (m : Nat) := (indices m).map fun pair => if pair.2 % 256 == pair.1 % 256 + 1 then (pair.1 % 256) / 2 else 4
def pack (row : Nat → List Nat) (p : Word → Bool) (x y z w : Word) :=
  (row (mask (p x) (p y) (p z) (p w))).map fun i => [x,y,z,w][i]!
