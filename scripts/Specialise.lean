-- Run with the definitions in Benchmarks/Expression/R.lean in scope.
def render : Expr → String
  | .x => "x"
  | .lit n => toString n
  | .add a b => "(" ++ render a ++ " + " ++ render b ++ ")"
  | .mul a b => "(" ++ render a ++ " * " ++ render b ++ ")"

def second : Expr :=
  .add (.mul .x (.add (.mul .x (.add .x (.lit 3))) (.lit 5))) (.lit 17)

def main : IO Unit := do
  IO.println "@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :="
  IO.println ("  xs.foldl (fun acc x => acc + " ++ render program ++ ") 0")
  IO.println "-- second expression"
  IO.println ("def residual (x : UInt64) : UInt64 := " ++ render second)
