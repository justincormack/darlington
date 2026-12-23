@[export darlington_kernel, noinline] def kernel (xs : Array UInt64) : Array UInt64 := Id.run do
  let mut out := xs
  for i in [:xs.size:16] do
    out := out.set! i (out[i]! + 1)
  return out
