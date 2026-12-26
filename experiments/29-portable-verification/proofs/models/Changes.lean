def evenWord (x : Word) := !(oddWord x)

def dword (m : Nat) := (indices m).map fun pair =>
  if pair.2 % 8 == pair.1 % 8 + 1 then (pair.1 % 8) / 2 else 4

-- Final count could be the count now. This suffices even with an empty suffix.
def Protected (seen : List Word) (xs : List Word) (width : Nat) :=
  (direct oddWord seen).length + width ≤ ((seen ++ xs).filter oddWord).length
