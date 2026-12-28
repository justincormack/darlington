import Base
namespace Pilot
-- setc followed by zero extension instead of ADC into zero.
def bit (t : Quad) : Quad :=
  fun i => if i.val = 3 then
    (if (t 3).val = 0 then ⟨0, by decide⟩ else ⟨1, by decide⟩) else t i

def step (norm : Quad → Nat) (f : Frame) : Nat × Frame :=
  if f.a.val > 3 ∨ f.b.val > 3 ∨ f.cap.val > 4 then (255, f) else
  let t := bit (rawAdd f.x f.y)
  let n := norm t
  if n > f.cap.val then (254, f) else
  (n, { f with out := rawCopy f.out t n })
end Pilot
