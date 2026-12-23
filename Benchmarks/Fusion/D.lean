@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  xs.foldl (fun acc x => if x % 2 == 0 then acc + x * x else acc) 0
