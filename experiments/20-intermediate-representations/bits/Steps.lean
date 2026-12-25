import Task

-- Combine words before projecting membership. Use mathematical shifts.
def project (x i : Nat) := decide ((x >>> (i % 64)) % 2 = 1)

def fused (n : Nat) (a b : Array UInt64) (i : Nat) : Bool :=
  let j := i / 64
  if i < n then project ((word a j).toNat ^^^ (word b j).toNat) i else false
