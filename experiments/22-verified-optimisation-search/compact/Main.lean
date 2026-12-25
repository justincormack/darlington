import Solution

namespace Pilot

def mix (z : UInt64) (x : UInt32) := z * 131 + x.toUInt64 + 1

@[noinline] def input (seed n : Nat) (cluster : Bool) : Words := Id.run do
  let mut a : Words := Array.emptyWithCapacity n
  let mut v := seed.toUInt32
  let mut high := (0 : UInt32)
  for i in [:n] do
    v := v * 1664525 + 1013904223
    if !cluster || i % 64 == 0 then high := v &&& 0x80000000
    a := a.push (high ||| (v &&& 0x7fffffff))
  return a

@[noinline] def consume (r : Result) (snapshot : Option Words) : UInt64 :=
  let z := r.1.foldl mix (mix r.1.size.toUInt64 r.2)
  match snapshot with
  | some a => a.foldl mix z
  | none => z

def trial (kind seed : Nat) (small : Bool) : IO (Nat × UInt64) := do
  let k := kind / 2
  let n := if small then seed % 18 else if k == 4 then 251 + seed%11 else 32765 + seed%7
  let t : UInt32 := if small then #[0,1,0x80000000,0xffffffff][seed/18%4]!
    else #[0x08000000,0x80000000,0x80000000,0xf8000000,0x80000000][k]!
  let xs := if small then
    (Array.range n).map fun j => (#[0, 0xffffffff, 0xfffffffe, 0xfffffffe, 2, 0x80000000, 1] : Words)[(j+seed)%7]!
    else input seed n (k == 2)
  -- Keep an observable snapshot until after the worker for odd classes only.
  let old := if kind%2 == 1 then some xs else none
  let start ← IO.monoNanosNow
  let out := target t xs
  let stop ← IO.monoNanosNow
  return (stop-start, consume out old)

def run (seed : Nat) (small : Bool) : IO Unit := do
  for k in [:if small then 2 else 10] do
    let mut ns := 0
    let mut z := (0 : UInt64)
    let count := if small then 72 else if k/2 == 4 then 384 else 4
    for i in [:count] do
      let (dt, u) ← trial k (seed+i) small
      ns := ns + dt
      z := z * 1009 + u
    IO.println s!"{k} {z} {ns}"
end Pilot

def main (args : List String) := Pilot.run args[0]!.toNat! (args.length > 1)
