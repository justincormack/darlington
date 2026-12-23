import Sparse.Core
open Sparse

-- The Python runner supplies arbitrary dynamic schedules. A dash requests
-- the proved fixed stride. Preparation is outside both kernel clocks.
def parseSchedule (n : Nat) (line : String) : List Nat :=
  if line == "-" then stride16 n
  else if line == "_" then []
  else (line.splitOn ",").map String.toNat!

@[noinline] def prepare (n : Nat) (kind : String) (seed : UInt64) : Values := Id.run do
  let mut state := seed
  let mut xs := Array.emptyWithCapacity n
  for _ in [:n] do
    state := state * 6364136223846793005 + 1442695040888963407
    let x := if kind == "zero" then 0 else if kind == "max" then 0xffffffffffffffff else state
    xs := xs.push x
  return xs

@[noinline] def digest (xs : Values) := xs.foldl (fun h x => h * 31 + x) 0

@[noinline] def update (mode : UInt8) (xs : Values) (is : List Nat) : Option Values :=
  match mode with
  | 0 => some (snapshot xs is)
  | 1 => some (current xs is)
  | _ => checked xs is

def sample (n reps : Nat) (kind : String) (shared : Bool) (mode : UInt8)
    (is : List Nat) : IO String := do
  let mut elapsed := 0
  let mut value : UInt64 := 0
  let mut original : UInt64 := 0
  for i in [:reps+3] do
    if mode == 3 then
      let start ← IO.monoNanosNow
      let result := classify n is
      let stop ← IO.monoNanosNow
      value := value + result.toUInt64
      if i >= 3 then elapsed := elapsed + (stop - start)
    else
      let xs := prepare n kind (i.toUInt64 + 42)
      let keep := if shared then some xs else none
      let start ← IO.monoNanosNow
      let result := update mode xs is
      let stop ← IO.monoNanosNow
      if i >= 3 then elapsed := elapsed + (stop - start)
      let some out := result | throw (IO.userError "bad bounds")
      value := value + digest out
      if let some old := keep then original := original + digest old
  return s!"{elapsed} {value} {original}"

def main : IO Unit := do
  let input ← IO.getStdin
  let output ← IO.getStdout
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let [n, reps, kind, own, mode, schedule] := line.trimAscii.toString.splitOn " "
      | throw (IO.userError "bad sample")
    let indices := parseSchedule n.toNat! schedule
    let result ← sample n.toNat! reps.toNat! kind (own == "shared") mode.toNat!.toUInt8 indices
    output.putStrLn result
    output.flush
