import Std
abbrev Words := Array UInt64
abbrev Flags := Array Bool
abbrev Kernel := (xs : Words) → (fs : Flags) → xs.size = fs.size → Words

def scanList (carry : UInt64) : List UInt64 → List Bool → List UInt64
  | x::xs, b::bs =>
    let y := if b then x else carry + x
    y :: scanList y xs bs
  | _, _ => []

def Goal (f : Kernel) : Prop :=
  ∀ xs fs h, (f xs fs h).toList = scanList 0 xs.toList fs.toList
