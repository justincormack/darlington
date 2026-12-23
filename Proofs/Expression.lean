theorem specialised (xs : List UInt64) : D.kernel xs = R.kernel xs := by
  simp [D.kernel, R.kernel, R.eval, R.program]

open R
def second : Expr :=
  .add (.mul .x (.add (.mul .x (.add .x (.lit 3))) (.lit 5))) (.lit 17)

def residual (x : UInt64) : UInt64 := ((x * ((x * (x + 3)) + 5)) + 17)

theorem second_example (x : UInt64) : eval second x = residual x := by
  simp [second, eval, residual]

#print axioms specialised
#print axioms second_example
