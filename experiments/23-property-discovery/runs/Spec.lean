import Std
abbrev Words := Array UInt32
abbrev Run := UInt32 × Nat
abbrev Result := Array Run
abbrev Kernel := Words → Result

-- The active run has value x and length extra + 1.
def finishRuns (x : UInt32) (extra : Nat) : List UInt32 → List Run
  | [] => [(x, extra+1)]
  | y::ys =>
    if x = y then finishRuns x (extra+1) ys
    else (x, extra+1) :: finishRuns y 0 ys

def encode : List UInt32 → List Run
  | [] => []
  | x::xs => finishRuns x 0 xs

def Goal (f : Kernel) : Prop := ∀ xs, (f xs).toList = encode xs.toList
