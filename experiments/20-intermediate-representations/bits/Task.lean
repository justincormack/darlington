import Std

-- Little-endian bits within each word. Missing words are zero.
def word (a : Array UInt64) (j : Nat) : UInt64 := a[j]?.getD 0

-- Membership in a subset of [0,n). Ignore padding and surplus words.
def member (n : Nat) (a : Array UInt64) (i : Nat) : Bool :=
  decide (i < n) && (word a (i / 64)).toNat.testBit (i % 64)

-- Query the symmetric difference with one bounds test and one bit extraction.
def target (n : Nat) (a b : Array UInt64) (i : Nat) : Bool :=
  if i < n then
    let j := i >>> 6
    let x := word a j ^^^ word b j
    ((x >>> UInt64.ofNat i) &&& 1) == 1
  else false

def Goal : Prop := ∀ (n : Nat) (a b : Array UInt64) (i : Nat),
  target n a b i = (member n a i ^^ member n b i)
