import Edit1
namespace Pilot
-- OR of a suffix is nonzero iff one of its operands is nonzero.
def width (t : Quad) : Nat :=
  let a := (t 3).val != 0
  let b := a || (t 2).val != 0
  let c := b || (t 1).val != 0
  let d := c || (t 0).val != 0
  a.toNat + b.toNat + c.toNat + d.toNat
end Pilot
