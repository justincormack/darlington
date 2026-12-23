import Sparse.Core
open Sparse

def main : IO Unit := do
  let repeated := [0, 0]
  let xs : Values := #[0]
  IO.println s!"snapshot {snapshot xs repeated}, current {current xs repeated}"
  unless snapshot xs repeated == #[1] && current xs repeated == #[2] &&
      checked xs repeated == some #[1] do throw (IO.userError "duplicate regression")
  let mut count := 0
  for n in [:33] do
    let a : Values := Array.ofFn (n := n) fun i => 0xffffffffffffffff - i.val.toUInt64
    for is in [[], [0], [n-1], [n], [0,0,n], [0,0], stride16 n, List.range n,
        (List.range n).reverse, List.range n ++ [0]] do
      let valid := is.all (· < n)
      let expected := if valid then some (snapshot a is) else none
      let kind := if !valid then 0 else if is.Nodup then 2 else 1
      unless classify n is == kind && checked a is == expected do
        throw (IO.userError s!"failed {n} {is}")
      count := count + 1
  unless checked #[0xffffffffffffffff] [0] == some #[0] do throw (IO.userError "wrap")
  IO.println s!"{count} schedules plus wraparound and duplicate regression passed"
