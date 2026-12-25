import Std

-- Retain the pre-push buffer across the call, forcing shared growth.
@[noinline] def last (a : Array UInt32) := (a.push 67, a)
def main : IO Unit := do
  let mut a : Array UInt32 := Array.emptyWithCapacity 32
  for i in [:67] do a := a.push i.toUInt32
  let pair := last a
  unless pair.1.toList == (List.range 68).map Nat.toUInt32 &&
      pair.2.toList == (List.range 67).map Nat.toUInt32 do
    throw (IO.userError "mismatch")
