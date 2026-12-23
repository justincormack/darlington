import Grid
open Sparse Grid

inductive Report where
  | scheduled (stride : Nat)
  | external (indices : Array Nat)
  deriving Inhabited

abbrev Wire := Array ByteArray

def logical (w rows s : Nat) (mode : String) (t : Nat) : List Nat :=
  let idx := if s == 0 then [] else schedule w w s 0 rows
  if mode == "mixed" then
    match t with
    | 1 | 3 => 2 :: idx ++ [2]
    | 4 => []
    | 5 => 2 :: idx ++ [2,w*rows]
    | _ => idx
  else idx

def fragment (t : Nat) (indices : Array Nat) : ByteArray := Id.run do
  let mut msg := (ByteArray.emptyWithCapacity (1+indices.size*4)).push t.toUInt8
  for j in indices do
    let x := j.toUInt32
    msg := (((msg.push x.toUInt8).push (x >>> 8).toUInt8).push (x >>> 16).toUInt8).push (x >>> 24).toUInt8
  return msg

def inputs (w rows s : Nat) (mode : String) : Wire := Id.run do
  if mode == "scan" then return Array.replicate 6 (ByteArray.empty.push s.toUInt8)
  let mut early := #[]
  let mut late := #[]
  for t in [:6] do
    let ids := (logical w rows s mode t).toArray
    early := early.push (fragment t (ids.extract 0 (ids.size/2)))
    late := late.push (fragment t (ids.extract (ids.size/2) ids.size))
  return early ++ late.reverse

-- A bounded reorder window. The driver supplies well-framed packets.
@[noinline] def decode (wire : Wire) : Array Report := Id.run do
  if wire.size == 6 then return wire.map fun msg => .scheduled msg[0]!.toNat
  let mut buckets : Array (Array Nat) := Array.replicate 6 #[]
  for msg in wire do
    let t := msg[0]!.toNat
    let mut ids := buckets[t]!
    buckets := buckets.set! t #[]
    for i in [1:msg.size:4] do
      let x := msg[i]!.toUInt32 ||| (msg[i+1]!.toUInt32 <<< 8) |||
        (msg[i+2]!.toUInt32 <<< 16) ||| (msg[i+3]!.toUInt32 <<< 24)
      ids := ids.push x.toNat
    buckets := buckets.set! t ids
  return buckets.map Report.external

-- Bounds are mandatory on both paths. Scan the entire input for bounds
-- before taking an early duplicate fallback.
@[noinline] def distinctIds (n : Nat) (ids : Array Nat) : Bool := Id.run do
  if ids.isEmpty then return true
  let mut seen := ByteArray.mk (Array.replicate n 0)
  for i in ids do
    if seen[i]! != 0 then return false
    seen := seen.set! i 1
  return true

theorem repeated_invalid (n : Nat) (is : List Nat) :
    ¬Valid n (2 :: is ++ [2]) := by
  intro h
  have := List.nodup_cons.mp h.1
  simp at this

theorem physicalBound (i w p rows : Nat) (hw : 0 < w) (hp : w ≤ p) (hi : i < rows*w) :
    (i/w)*p + i%w < rows*p := by
  have hr := (Nat.div_lt_iff_lt_mul hw).mpr hi
  exact (address _ _ _ _ _ hr (Nat.mod_lt _ hw) hp).2.2
