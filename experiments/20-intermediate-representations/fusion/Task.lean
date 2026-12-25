import Std
def target (xs : Array Nat) (p : Nat → Bool) (f : Nat → Nat) :=
  xs.foldl (fun z x => if p x then z + f x else z) 0

def Goal : Prop := ∀ (xs : Array Nat) (p : Nat → Bool) (f : Nat → Nat),
  target xs p f = ((xs.filter p).map f).foldl (· + ·) 0
