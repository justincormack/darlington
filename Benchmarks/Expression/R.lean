inductive Expr where
  | x
  | lit (n : UInt64)
  | add (a b : Expr)
  | mul (a b : Expr)

def eval (e : Expr) (x : UInt64) : UInt64 :=
  match e with
  | .x => x
  | .lit n => n
  | .add a b => eval a x + eval b x
  | .mul a b => eval a x * eval b x

def program : Expr :=
  .add (.mul (.add .x (.lit 7)) (.add .x (.lit 11))) (.mul .x (.lit 13))

@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  xs.foldl (fun acc x => acc + eval program x) 0
