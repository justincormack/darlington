import Codec
import Std

theorem roundtrip (x : UInt64) :
    assemble (byte x 0) (byte x 8) (byte x 16) (byte x 24)
      (byte x 32) (byte x 40) (byte x 48) (byte x 56) = x := by
  unfold assemble byte
  bv_decide

theorem fits (i n : Nat) (h : i < n) : i*8+7 < n*8 := by omega
