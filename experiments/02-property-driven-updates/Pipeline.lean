import Sparse.Caller
open Sparse

def test : IO Unit := do
  for n in [0,1,15,16,17,256,4096,32768] do
    for mode in [0,1,2] do
      let a := prepare n 42
      for is in [stride16 n, List.range n] do
        let expected := snapshot a is
        let (_, r, b) ← retain mode (prepare n 42) is
        let (_, e, c) ← early mode (prepare n 42) is
        let (_, x, y) ← required mode (prepare n 42) is
        unless b == expected && c == expected && y == expected && x == a &&
              r == e && e == digest a do throw (IO.userError "incorrect pipeline")

def main (args : List String) : IO Unit := do
  if args == ["test"] then
    test
    return
  let input ← IO.getStdin
  let output ← IO.getStdout
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let [len, count, pattern, caller, mode] := line.trimAscii.toString.splitOn " "
      | throw (IO.userError "bad sample")
    let n := len.toNat!
    let is := if pattern == "dense" then List.range n else stride16 n
    let c := caller.toNat!.toUInt8
    let m := mode.toNat!.toUInt8
    let mut total := 0
    let mut inner := 0
    let mut original : UInt64 := 0
    let mut value : UInt64 := 0
    for i in [:count.toNat!+3] do
      let seed := i.toUInt64+42
      let start ← IO.monoNanosNow
      let result ← pipeline c m n seed is
      let stop ← IO.monoNanosNow
      let (elapsed, x, y) := result
      if i >= 3 then
        total := total + (stop - start)
        inner := inner + elapsed
      original := original + x
      value := value + y
    output.putStrLn s!"{inner} {total} {original} {value}"
    output.flush
