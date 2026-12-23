import Ops
import Std

theorem sat_correct (x y : U) : satFix x y = satSpec x y := by
  apply UInt64.toNat_inj.mp
  unfold satFix satSpec
  have hx := x.toNat_lt
  have hy := y.toNat_lt
  split <;> simp [UInt64.lt_iff_toNat_lt] at * <;> omega

theorem rot13_correct (x y : U) : rotConst x y = rotConstLib x y := by
  unfold rotConst rotConstLib rotLib rotFix
  simp [BitVec.rotateLeft, BitVec.rotateLeftAux]
  bv_decide
