import Solution

namespace Pilot

def mix (z : UInt64) (x : Nat) := z * 131 + x.toUInt64 + 1

@[noinline] def input (seed n k : Nat) : List Request :=
  (List.range n).map fun j =>
    let v := j * 137 + seed * 17
    let push := match k with
      | 0 => j < 150 || v%7 < 4
      | 1 => j%2 == 0
      | 2 => (j+seed)%41 < 14
      | 3 => j%257 < 128
      | _ => seed.testBit j
    if push then some (v%43) else none

@[noinline] def consume (r : Result) : UInt64 :=
  let z := r.1.foldl (fun s p =>
    mix (mix s (if p.1 then 1 else 0)) ((p.2.map (·+1)).getD 0)) 0
  r.2.foldl mix (mix z 991)

def trial (k seed : Nat) (small : Bool) : IO (Nat × UInt64) := do
  let caps := match k with
    | 0 => #[1,8,32,128]
    | 1 => #[0,1,2,7,8,9]
    | 2 => #[3,15,17,31,33]
    | _ => #[63,64,65,127,128,129]
  let c := if small then seed/256 else caps[seed%caps.size]!
  let ops := if small then input (seed%256) 8 4 else input seed 1024 k
  let start ← IO.monoNanosNow
  let out := target c ops
  let stop ← IO.monoNanosNow
  return (stop-start, consume out)

def run (seed : Nat) (small : Bool) : IO Unit := do
  for k in [:if small then 1 else 4] do
    let mut ns := 0
    let mut z := (0 : UInt64)
    for i in [:if small then 9*256 else 32] do
      let (dt, u) ← trial k (seed+i) small
      ns := ns + dt
      z := z * 1009 + u
    IO.println s!"{k} {z} {ns}"
end Pilot

def main (args : List String) := Pilot.run args[0]!.toNat! (args.length > 1)
