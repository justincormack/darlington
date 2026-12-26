import Lean
open Lean

-- Retain dependencies through generated helper constants, including proof terms.
def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{ module := `Batch }] {}
  let some mod := env.getModuleIdxFor? (args.headD "").toName | throw (IO.userError "missing target")
  for (name, info) in env.constants.toList do
    if env.getModuleIdxFor? name == some mod then
      let deps := info.type.getUsedConstants ++
        ((info.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[]
      let localDeps := deps.filter fun d => env.getModuleIdxFor? d == some mod
      IO.println (toJson (name.toString, localDeps.map Name.toString)).compress
