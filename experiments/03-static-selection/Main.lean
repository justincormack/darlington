import Policy

def main (args : List String) : IO Unit := do
  let [len, step, count] := args | throw (IO.userError "length step reps")
  let n := len.toNat!
  let s := step.toNat!
  let mut construction := 0
  let mut kernel := 0
  let mut total := 0
  let mut old : UInt64 := 0
  let mut new : UInt64 := 0
  for i in [:count.toNat!+3] do
    let seed := i.toUInt64+42
    let start ← IO.monoNanosNow
    let (build, inner, a, b) ← runCase n s seed
    let stop ← IO.monoNanosNow
    if i >= 3 then
      total := total + (stop-start)
      construction := construction + build
      kernel := kernel + inner
    old := old + a
    new := new + b
  IO.println s!"{total} {construction} {kernel} {old} {new}"
