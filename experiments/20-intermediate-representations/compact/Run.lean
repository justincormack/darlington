def check : IO Nat := do
  let mut count := 0
  for n in [:9] do
    for bits in [:2^n] do
      let a := (Array.range n).map (fun i => (i, bits.testBit i))
      let p := fun x : Nat × Bool => x.2
      let b := target p a
      unless b.toList == a.toList.filter p && b == fresh p a &&
          b == copyKept p a 0 a.toList do throw (IO.userError "compact")
      count := count+1
  return count

@[noinline] def run (fast : Bool) (a : Array Nat) (j : Nat) :=
  let p := fun x => decide ((x+j)%7 < 3)
  if fast then target p a else fresh p a

def workload (fast : Bool) (seed : Nat) : Nat := Id.run do
  let mut z := 0
  for j in [:150] do
    let a := (Array.range 20000).map (fun i => i ^^^ seed)
    let b := run fast a j
    z := z + b.size + b[200]!
  return z
