import Candidate

@[noinline] def inputs (n : Nat) (seed : UInt64) : List UInt64 := Id.run do
  let mut state := seed
  let mut xs := []
  for _ in [:n] do
    state := state * 6364136223846793005 + 1442695040888963407
    xs := (state >>> 32) :: xs
  return xs

def sample (n reps : Nat) (shared : Bool) : IO Unit := do
  let mut total := 0
  let mut checksum : UInt64 := 0
  let mut original : UInt64 := 0
  for i in [:reps + 3] do
    let xs := (inputs n (i.toUInt64 + 42)).toArray
    let keep := if shared then some xs else none
    let start ← IO.monoNanosNow
    let result := kernel xs
    let stop ← IO.monoNanosNow
    if i >= 3 then total := total + (stop - start)
    checksum := checksum + result.foldl (· + ·) 0
    if let some ys := keep then
      original := original + ys.foldl (· ^^^ ·) 0
  IO.println s!"{total} {checksum} {original}"

def main (args : List String) : IO Unit := do
  match args with
  | [n, reps, share] => sample n.toNat! reps.toNat! (share == "shared")
  | _ => throw (IO.userError "expected size repetitions unique|shared")
