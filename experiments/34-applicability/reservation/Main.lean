import Solution

def source (k seed : Nat) : Words := Id.run do
  let mut a := #[]
  let r := #[10,11,48,96,96,1][k]!
  for j in [:r] do
    let width := match k with
      | 3 => if j < 48 then 1 else 20 + seed%9
      | 4 => if j < 48 then 20 + seed%9 else 1
      | 5 => 321 + seed%32
      | _ => 1
    for _ in [:width] do a := a.push (seed+j).toUInt32
  return a

@[noinline] def digest (out : Result) : UInt64 :=
  out.foldl (fun z p => z*131 + p.1.toUInt64 + p.2.toUInt64) 0

def main (args : List String) : IO Unit := do
  let seed := args[0]!.toNat!
  for k in [:6] do
    let xs := source k seed
    let n := if args.length > 1 then 1 else if k < 3 then 3000 else 350
    let mut z : UInt64 := 0
    let start ← IO.monoNanosNow
    for _ in [:n] do
      let out := target 32 xs
      z := z + digest out
    let stop ← IO.monoNanosNow
    IO.println s!"{k} {z} {n} {stop-start}"
