import Slices

theorem rectangleBounds (t q x w p : Nat) (hx : x ≤ 1) (hw : 0 < w)
    (hp : w ≤ p) (j : Nat) (hj : j < 6) :
    let r := (t+q)%3+j
    r*p+x+(w-1) ≤ r*p+w ∧ r*p+w ≤ 8*p := by
  dsimp
  have h : (t+q)%3+j+1 ≤ 8 := by omega
  have := Nat.mul_le_mul_right p h
  rw [Nat.succ_mul] at this
  omega

theorem sliceAlignment (base r w x : Nat) (h : base % 16 = 0) :
    (base + (r*(w+w%2)+x)*8) % 16 = 0 ↔ x % 2 = 0 := by
  rw [word_offset _ _ h, Nat.add_mod]
  have he : (r*(w+w%2)) % 2 = 0 := by
    rw [Nat.mul_mod]
    have : (w+w%2) % 2 = 0 := by omega
    simp [this]
  simp [he]
