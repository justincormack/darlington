import Spec
def target : Kernel := fun xs => (encode xs.toList).toArray
theorem answer : Goal target := by
  intro xs
  simp [target]
