@[specialize] def reduce (step : UInt64 → UInt64 → UInt64) (acc : UInt64) (xs : List UInt64) : UInt64 :=
  match xs with
  | [] => acc
  | x :: rest => reduce step (step acc x) rest

@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  reduce (fun h x => h * 16777619 ^^^ x) 0 xs
