@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  ((xs.filter (fun x => x % 2 == 0)).map (fun x => x * x)).foldl (· + ·) 0
