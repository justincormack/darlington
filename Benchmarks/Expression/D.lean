@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  xs.foldl (fun acc x => acc + (((x + 7) * (x + 11)) + (x * 13))) 0
