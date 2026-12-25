import Solution
import Lean

-- Elaborate the public result in an independent module.
example : Goal := answer

open Lean in
run_cmd do
  let env ← getEnv
  let permitted := [`propext, `Classical.choice, `Quot.sound]
  let axioms ← collectAxioms `answer
  IO.println s!"AXIOMS {axioms}"
  unless axioms.all permitted.contains do throwError "unapproved dependency"
  let origin := fun (n : Name) =>
    ((env.getModuleIdxFor? n).map fun i => env.header.moduleNames[i.toNat]!).getD .anonymous
  unless origin `answer == `Solution && origin `Goal == `Task do throwError "wrong origin"
  let mut todo := #[`answer]
  let mut seen : NameSet := {}
  while !todo.isEmpty do
    let n := todo.back!
    todo := todo.pop
    if seen.contains n then continue
    seen := seen.insert n
    let some info := env.find? n | continue
    let ty := info.type.getUsedConstants
    let val := ((info.value? true).map Expr.getUsedConstants).getD #[]
    for (kind, names) in [("type",ty),("body",val)] do
      for m in names do
        let mod := origin m
        IO.println ("EDGE " ++ (toJson [n.toString,kind,m.toString,mod.toString]).compress)
        if [`Solution, `Proofs, `Steps].contains mod then todo := todo.push m
  IO.println "ACCEPT"
