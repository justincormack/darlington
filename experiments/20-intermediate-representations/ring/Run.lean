def check : IO Nat := do
  let mut count := 0
  for c in [:6] do
    for bits in [:4096] do
      let ops := (List.range 12).map (fun i => if bits.testBit i then some i else none)
      let x := target c ops
      unless x == fifo c [] ops && x == model c (fun _ => none) 0 0 ops do
        throw (IO.userError "ring")
      count := count+1
  return count

@[noinline] def run (fast : Bool) (ops : List (Option Nat)) :=
  if fast then target 128 ops else fifo 128 [] ops

def workload (fast : Bool) (seed : Nat) : Nat := Id.run do
  let mut z := 0
  for j in [:60] do
    let ops := (List.range 1024).map (fun i => if i < 128 || i%2 == 1 then some (i+seed+j) else none)
    let b := run fast ops
    z := z + b.foldl (fun a x => a+x.getD 0) 0
  return z
