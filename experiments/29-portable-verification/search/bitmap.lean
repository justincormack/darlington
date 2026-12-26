import Std
namespace Models27
-- HELPERS

-- Correct boundary prefix entries and partial counts are premises.
theorem delivery (prior span : List Int) (left right : Int)
    (low : 0 ≤ span.sum + right - left)
    (high : span.sum + right - left ≤ 524288) :
    ((prior ++ span).sum + right - (prior.sum + left)) % (2^32 : Int)
       = span.sum + right - left := by
-- PROOF
#print axioms delivery
end Models27
