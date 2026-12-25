def check : IO Nat := do
  let mut count := 0
  let words : List (Array UInt64) := [#[], #[0], #[1], #[0xffffffffffffffff, 5], #[2^63, 0, 17]]
  for a in words do
    for b in words do
      for n in [0, 1, 63, 64, 65, 127, 128, 129, 2^64+2] do
        for i in List.range 140 ++ [2^64,2^64+1,2^64+2] do
          let x := target n a b i
          unless x == (member n a i ^^ member n b i) && x == fused n a b i do
            throw (IO.userError "bits")
          count := count+1
  return count

def workload (fast : Bool) (seed : Nat) : Nat := Id.run do
  let a := (Array.range 256).map (fun i => UInt64.ofNat (i*0xabcdef0123456789))
  let b := (Array.range 256).map (fun i => UInt64.ofNat (i+seed))
  let mut z := 0
  for j in [:1000000] do
    let i := (j*137)%16384
    let x := if fast then target 16361 a b i else (member 16361 a i ^^ member 16361 b i)
    if x then z := z + 1
  return z
