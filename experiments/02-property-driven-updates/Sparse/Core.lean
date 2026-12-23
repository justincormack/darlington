namespace Sparse

abbrev Values := Array UInt64

def writeFrom (original out : Values) : List Nat → Values
  | [] => out
  | i :: rest => writeFrom original (out.set! i (original[i]! + 1)) rest

@[export sparse_snapshot, noinline] def snapshot (xs : Values) (indices : List Nat) :=
  writeFrom xs xs indices

@[export sparse_current, noinline] def current (out : Values) : List Nat → Values
  | [] => out
  | i :: rest => current (out.set! i (out[i]! + 1)) rest

def stride16 (n : Nat) := List.range' 0 ((n + 15) / 16) 16

-- Check bounds first, including any suffix after a duplicate.
@[export sparse_classify, noinline] def classify (n : Nat) (indices : List Nat) : UInt8 := Id.run do
  if !indices.all (· < n) then return 0
  if indices.isEmpty then return 2
  let mut seen := ByteArray.mk (Array.replicate n 0)
  for i in indices do
    if seen[i]! != 0 then return 1
    seen := seen.set! i 1
  return 2

@[export sparse_checked, noinline] def checked (xs : Values) (indices : List Nat) : Option Values :=
  match classify xs.size indices with
  | 0 => none
  | 1 => some (snapshot xs indices)
  | _ => some (current xs indices)
end Sparse
