import Codec

@[extern "measure_rows"] opaque measureRows (xs : @& ByteArray) (n : USize)
  (expected : UInt64) : IO Unit

def main : IO Unit := do
  for n in [32,31,32771] do
    let mut x : UInt64 := 17
    let mut h : UInt64 := 0
    let mut xs := ByteArray.emptyWithCapacity (4*n*8)
    for _ in [:4*n] do
      x := x * 6364136223846793005 + 1442695040888963407
      xs := pushLE xs x
      h := h+x
    measureRows xs n.toUSize h
