import Std
def scan (xs : List Nat) (total : Nat) (out : Array Nat) : Array Nat :=
  match xs with
  | [] => out
  | x :: rest => scan rest (total+x) (out.push (total+x))

def sums (xs : List Nat) : List Nat :=
  match xs with
  | [] => []
  | x :: rest => x :: (sums rest).map (x + ·)

def Goal : Prop := ∀ xs, (scan xs 0 #[]).toList = sums xs
