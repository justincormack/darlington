def reduce (acc : UInt64) (xs : List UInt64) : UInt64 :=
  match xs with
  | [] => acc
  | x :: rest => reduce (acc * 16777619 ^^^ x) rest

@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  reduce 0 xs
