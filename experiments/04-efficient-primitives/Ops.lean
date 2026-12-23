abbrev U := UInt64

@[export rot_lib] def rotLib (x y : U) := UInt64.ofBitVec (x.toBitVec.rotateLeft y.toNat)
@[export rot_fix] def rotFix (x y : U) := (x <<< y) ||| (x >>> (0-y))
@[export rot_const] def rotConst (x _ : U) := rotFix x 13
@[export rot_const_lib] def rotConstLib (x _ : U) := rotLib x 13

@[export clz_lib] def clzLib (x _ : U) := UInt64.ofBitVec x.toBitVec.clz
@[export clz_spec] def clzSpec (x _ : U) :=
  if x == 0 then 64 else (63 - x.toNat.log2).toUInt64

@[export pop_lib] def popLib (x _ : U) := UInt64.ofBitVec x.toBitVec.cpop
@[export pop_spec] def popSpec (x _ : U) : U := Id.run do
  let mut n : U := 0
  for i in [:64] do n := n + ((x >>> i.toUInt64) &&& 1)
  return n

@[export pop_fix] def popFix (x _ : U) :=
  let x := x - ((x >>> 1) &&& (0x5555555555555555 : U))
  let x := (x &&& (0x3333333333333333 : U)) + ((x >>> 2) &&& (0x3333333333333333 : U))
  let x := (x + (x >>> 4)) &&& (0x0f0f0f0f0f0f0f0f : U)
  (x * (0x0101010101010101 : U)) >>> 56

@[export clz_fix] def clzFix (x y : U) :=
  let x := x ||| (x >>> 1)
  let x := x ||| (x >>> 2)
  let x := x ||| (x >>> 4)
  let x := x ||| (x >>> 8)
  let x := x ||| (x >>> 16)
  (64 : U) - popFix (x ||| (x >>> 32)) y

@[export sat_spec] def satSpec (x y : U) := (min (x.toNat + y.toNat) (2^64-1)).toUInt64
@[export sat_fix] def satFix (x y : U) := if x+y < x then ~~~(0 : U) else x+y

structure Wide where
  lo : U
  hi : U
  deriving DecidableEq

@[export wide_spec] def wideSpec (x y : U) : Wide :=
  let p := x.toNat * y.toNat
  ⟨p.toUInt64, (p / 2^64).toUInt64⟩

@[export wide_fix] def wideFix (x y : U) : Wide :=
  let a := x &&& (0xffffffff : U)
  let b := x >>> 32
  let c := y &&& (0xffffffff : U)
  let d := y >>> 32
  let t := b*c + ((a*c) >>> 32)
  let u := a*d + (t &&& (0xffffffff : U))
  ⟨x*y, b*d + (t >>> 32) + (u >>> 32)⟩

@[extern "run_ops"] opaque runOps : IO Unit
def main := runOps
