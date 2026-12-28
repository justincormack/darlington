import Std
namespace Smoke35
def addOverflow (a b : BitVec 64) : BitVec 64 × Bool :=
  (a + b, decide (a.toNat + b.toNat ≥ 2^64))
def adc (v1 v2 : BitVec 64) (v3 : Bool) : BitVec 64 × Bool :=
  let v6 := addOverflow v1 v2
  let v4 := v6.1
  let v5 := v6.2
  let v10 := if v3 then 1#64 else 0#64
  let v9 := addOverflow v4 v10
  let v7 := v9.1
  let v8 := v9.2
  let v11 := v5 || v8
  let v0 := (v7, v11)
  v0

theorem exact_adc (a b : BitVec 64) (cin : Bool) :
    let r := adc a b cin
    r.1.toNat + (if r.2 then 2^64 else 0) = a.toNat + b.toNat + (if cin then 1 else 0) := by
  have ha := a.isLt
  have hb := b.isLt
  cases cin <;> simp [adc, addOverflow, BitVec.toNat_add] <;> split <;> omega
#print axioms exact_adc
end Smoke35
