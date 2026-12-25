import Std
abbrev Words := Array UInt32
abbrev Run := UInt32 × Nat
abbrev Result := Array Run
abbrev OldKernel := Words → Result

-- The active run has value x and length extra + 1.
def finishRuns (x : UInt32) (extra : Nat) : List UInt32 → List Run
  | [] => [(x, extra+1)]
  | y::ys =>
    if x = y then finishRuns x (extra+1) ys
    else (x, extra+1) :: finishRuns y 0 ys

def encode : List UInt32 → List Run
  | [] => []
  | x::xs => finishRuns x 0 xs

def OldGoal (f : OldKernel) : Prop := ∀ xs, (f xs).toList = encode xs.toList

-- New contract. The cap is positive. The active run already has extra+1 words.
abbrev Kernel := Nat → Words → Result

def finish (limit : Nat) (x : UInt32) (extra : Nat) : List UInt32 → List Run
  | [] => [(x,extra+1)]
  | y::ys =>
    if x = y ∧ extra+1 < limit then finish limit x (extra+1) ys
    else (x,extra+1) :: finish limit y 0 ys

def chunk (limit : Nat) : List UInt32 → List Run
  | [] => []
  | x::xs => finish limit x 0 xs

def Goal (f : Kernel) : Prop := ∀ limit, 0 < limit → ∀ xs, (f limit xs).toList = chunk limit xs.toList
