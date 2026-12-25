import Spec
def target : Kernel := fun t xs =>
  (xs.filter (fun x => x < t), xs.filter (fun x => t ≤ x))
theorem answer : Goal target := by
  intro t xs
  simp [target]
