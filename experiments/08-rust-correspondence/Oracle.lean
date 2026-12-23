import Updates
import Lean.Data.Json

open Lean Wire Interval

structure Input where
  width : Nat
  packets : List (List Nat)
  deriving FromJson

-- Same initial grid as the 05 boxed reference and Rust Grid::prepare.
def initial (i : Nat) : UInt64 :=
  match i % 127 with
  | 0 => 0xffffffffffffffff
  | 1 => 0xfffffffffffffffe
  | _ => i.toUInt64 * 6364136223846793005 + 1442695040888963407

def observed (batch : Batch) (history : List Observation) : Json :=
  let reports := match batch with
    | .scheduled ss => toJson (ss.map UInt8.toNat)
    | .external rs => toJson rs
  let states := history.map fun (ok,a) => Json.arr #[toJson ok, toJson (a.map UInt64.toNat)]
  Json.arr #[reports, toJson states]

def main (args : List String) : IO Unit := do
  let input ← IO.FS.Handle.mk args.head! .read
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let c ← IO.ofExcept ((Json.parse line).bind (fromJson? (α := Input)))
    unless c.packets.all (·.all (· < 256)) do throw (IO.userError "byte range")
    let packets := c.packets.map (List.map Nat.toUInt8)
    let xs := (Array.range (8 * c.width)).map initial
    let ref := run materialise reference c.width xs packets
    let fast := run borrow once c.width xs packets
    unless ref == fast do throw (IO.userError "model disagreement")
    match ref with
    | none => IO.println "null"
    | some (batch,steps) => IO.println (observed batch steps).compress
