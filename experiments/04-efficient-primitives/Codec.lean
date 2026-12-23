@[inline] def byte (x : UInt64) (shift : UInt64) := (x >>> shift).toUInt8

@[inline] def assemble (a b c d e f g h : UInt8) : UInt64 :=
  a.toUInt64 ||| (b.toUInt64 <<< 8) ||| (c.toUInt64 <<< 16) ||| (d.toUInt64 <<< 24) |||
  (e.toUInt64 <<< 32) ||| (f.toUInt64 <<< 40) ||| (g.toUInt64 <<< 48) ||| (h.toUInt64 <<< 56)

@[inline] def readLE (xs : ByteArray) (i : Nat) :=
  let j := i*8
  assemble xs[j]! xs[j+1]! xs[j+2]! xs[j+3]! xs[j+4]! xs[j+5]! xs[j+6]! xs[j+7]!

@[inline] def pushLE (xs : ByteArray) (x : UInt64) :=
  ((((((((xs.push (byte x 0)).push (byte x 8)).push (byte x 16)).push (byte x 24)).push
    (byte x 32)).push (byte x 40)).push (byte x 48)).push (byte x 56))

@[inline] def writeLE (xs : ByteArray) (i : Nat) (x : UInt64) :=
  let j := i*8
  let xs := xs.set! j (byte x 0)
  let xs := xs.set! (j+1) (byte x 8)
  let xs := xs.set! (j+2) (byte x 16)
  let xs := xs.set! (j+3) (byte x 24)
  let xs := xs.set! (j+4) (byte x 32)
  let xs := xs.set! (j+5) (byte x 40)
  let xs := xs.set! (j+6) (byte x 48)
  xs.set! (j+7) (byte x 56)
