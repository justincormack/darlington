import Sparse.Core

namespace Sparse

@[noinline] def prepare (n : Nat) (seed : UInt64) : Values := Id.run do
  let mut state := seed
  let mut xs := Array.emptyWithCapacity n
  for _ in [:n] do
    state := state * 6364136223846793005 + 1442695040888963407
    xs := xs.push state
  return xs

@[noinline] def digest (xs : Values) := xs.foldl (fun h x => h * 31 + x) 0

@[noinline] def applyUpdate (mode : UInt8) (xs : Values) (is : List Nat) : Values :=
  match mode with
  | 0 => snapshot xs is
  | 1 => current xs is
  | _ => (checked xs is).get!

-- Both arrays cross the boundary into a downstream consumer.
@[noinline] def consumePair (pair : Values × Values) : UInt64 × UInt64 :=
  (digest pair.1, digest pair.2)

def retain (mode : UInt8) (xs : Values) (is : List Nat) : IO (Nat × UInt64 × Values) := do
  let start ← IO.monoNanosNow
  let out := applyUpdate mode xs is
  let stop ← IO.monoNanosNow
  return (stop - start, digest xs, out)

def early (mode : UInt8) (xs : Values) (is : List Nat) : IO (Nat × UInt64 × Values) := do
  let original := digest xs
  let start ← IO.monoNanosNow
  let out := applyUpdate mode xs is
  let stop ← IO.monoNanosNow
  return (stop - start, original, out)

@[noinline] def required (mode : UInt8) (xs : Values) (is : List Nat) : IO (Nat × Values × Values) := do
  let start ← IO.monoNanosNow
  let out := applyUpdate mode xs is
  let stop ← IO.monoNanosNow
  return (stop - start, xs, out)

@[noinline] def pipeline (caller mode : UInt8) (n : Nat) (seed : UInt64) (is : List Nat) :
    IO (Nat × UInt64 × UInt64) := do
  let xs := prepare n seed
  if caller == 2 then
    let (t, pair) ← required mode xs is
    return (t, consumePair pair)
  let (t, original, out) ← if caller == 0 then retain mode xs is else early mode xs is
  return (t, original, digest out)
end Sparse
