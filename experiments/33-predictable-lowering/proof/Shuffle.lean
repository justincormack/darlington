import Pop32
open Pop32
namespace Shuffle33

-- Logical operation on an index byte. True bit count on a nibble.
def nibble (b : B) := ((b >>> 0) &&& 1) + ((b >>> 1) &&& 1) +
    ((b >>> 2) &&& 1) + ((b >>> 3) &&& 1)
theorem lookup (b : B) (h : b < 16) : lookupByte table b = nibble b := by
  unfold table lookupByte nibble
  bv_decide
theorem applyPhysical (r : RF) (x : Nat → Q) (d t s l : Nat) (j : Fin 8)
    (ht : r t = tab) (hs : r s l j < 16) :
    step x r (.shuf d t s) d l j = nibble (r s l j) := by
  simp [step, put, shuffle, ht, validTable]
  exact lookup _ hs
end Shuffle33
