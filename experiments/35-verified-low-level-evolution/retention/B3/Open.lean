import R2
namespace Pilot

def newNorm (t : Quad) : Nat :=
  if (t 3).val ≠ 0 then 4 else
  if (t 2).val ≠ 0 then 3 else
  if (t 1).val ≠ 0 then 2 else
  if (t 0).val ≠ 0 then 1 else 0

theorem open_ok (f : Frame) (h : Admissible f) : Spec f (step newNorm f) :=
  ok1 f h

end Pilot
