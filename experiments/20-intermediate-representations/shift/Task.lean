import Std

def slide (a : Array Nat) (i : Nat) : Nat → Array Nat
  | 0 => a
  | k+1 => slide (a.setIfInBounds i a[i+1]!) (i+1) k

def rotate (a : Array Nat) : Array Nat :=
  if a.size = 0 then a else
    (slide a 0 (a.size-1)).setIfInBounds (a.size-1) a[0]!

def Goal : Prop := ∀ a : Array Nat, (rotate a).toList = a.toList.drop 1 ++ a.toList.take 1
