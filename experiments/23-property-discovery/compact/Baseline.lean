import Spec

def target : Kernel := fun t xs =>
  let ys := xs.filter fun x => decide (x < t)
  (ys, ys.foldl (· + ·) 0)

theorem answer : Goal target := by
  intro t xs
  simp [target, ← Array.foldl_toList]
