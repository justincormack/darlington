-- The smoke test. The runner substitutes one family member in a private build tree.
@[export darlington_kernel, noinline] def kernel (xs : List UInt64) : UInt64 :=
  xs.foldl (· + ·) 0
