import Given
namespace Pilot
def rawAdd (x y : Triple) : Quad :=
  let p := adc (x 0) (y 0) 0
  let q := adc (x 1) (y 1) p.2
  let r := adc (x 2) (y 2) q.2
  fun i => match i.val with
    | 0 => p.1
    | 1 => q.1
    | 2 => r.1
    | _ => ⟨r.2.val, Nat.lt_of_lt_of_le r.2.isLt (by decide : 2 ≤ radix)⟩

def rawNorm (t : Quad) : Nat :=
  if (t 3).val ≠ 0 then 4 else
  if (t 2).val ≠ 0 then 3 else
  if (t 1).val ≠ 0 then 2 else
  if (t 0).val ≠ 0 then 1 else 0

def rawCopy (old t : Quad) (n : Nat) : Quad :=
  fun i => if i.val < n then t i else old i

def rawRun (f : Frame) : Nat × Frame :=
  if f.a.val > 3 ∨ f.b.val > 3 ∨ f.cap.val > 4 then (255, f) else
  let t := rawAdd f.x f.y
  let n := rawNorm t
  if n > f.cap.val then (254, f) else
  (n, { f with out := rawCopy f.out t n })


end Pilot
