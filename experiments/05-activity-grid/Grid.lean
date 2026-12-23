import Sparse.Range
open Sparse
namespace Grid

@[inline] def inc (x : UInt64) := if x == 0xffffffffffffffff then x else x + 1

-- One range per row, with physical pitch p and logical width w.
def schedule (w p s b : Nat) : Nat → List Nat
  | 0 => []
  | n+1 => List.range' b (visits w s) s ++ schedule w p s (b+p) n

@[specialize] def columns (f : α → Nat → α) (out : α) (i s : Nat) : Nat → α
  | 0 => out
  | k+1 => columns f (f out i) (i+s) s k

@[specialize] def scan (f : α → Nat → α) (out : α) (p s k b : Nat) : Nat → α
  | 0 => out
  | n+1 => scan f (columns f out b s k) p s k (b+p) n

@[inline] def change (out : Values) (i : Nat) := out.set! i (inc out[i]!)
@[inline] def copyChange (xs out : Values) (i : Nat) := out.set! i (inc xs[i]!)

theorem rowBounds (w b s : Nat) (hs : 0 < s) (i : Nat)
    (hi : i ∈ List.range' b (visits w s) s) : b ≤ i ∧ i < b+w := by
  have h := List.map_add_range' (a := b) 0 (visits w s) s
  rw [Nat.add_zero] at h
  rw [← h] at hi
  obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hi
  have := (validRange w s hs).2 j hj
  omega

theorem validRows (w p s b n : Nat) (hs : 0 < s) (hp : w ≤ p) :
    Valid (b+n*p) (schedule w p s b n) ∧ ∀ i ∈ schedule w p s b n, b ≤ i := by
  induction n generalizing b with
  | zero => simp [schedule, Valid]
  | succ n ih =>
    obtain ⟨⟨fresh,upper⟩,lower⟩ := ih (b+p)
    rw [schedule, Nat.succ_mul]
    refine ⟨⟨List.nodup_append.mpr ⟨List.nodup_range' s hs, fresh, ?_⟩, ?_⟩, ?_⟩
    · intro i hi j hj
      have := rowBounds w b s hs i hi
      have := lower j hj
      omega
    · intro i hi
      rcases List.mem_append.mp hi with h | h
      · have := rowBounds w b s hs i h
        omega
      · have := upper i h
        omega
    · intro i hi
      rcases List.mem_append.mp hi with h | h
      · exact (rowBounds w b s hs i h).1
      · exact Nat.le_trans (Nat.le_add_right ..) (lower i h)

theorem columnsFold (f : α → Nat → α) (out : α) (i s k : Nat) :
    columns f out i s k = (List.range' i k s).foldl f out := by
  induction k generalizing i out with
  | zero => rfl
  | succ k ih => rw [columns, List.range'_succ, List.foldl_cons, ih]

theorem scanFold (f : α → Nat → α) (out : α) (w p s b n : Nat) :
    scan f out p s (visits w s) b n = (schedule w p s b n).foldl f out := by
  induction n generalizing b out with
  | zero => rfl
  | succ n ih => rw [scan, schedule, List.foldl_append, ih, columnsFold]

theorem remaining (xs out : Values) (is : List Nat) (ok : Valid out.size is)
    (same : ∀ i ∈ is, out[i]! = xs[i]!) :
    is.foldl change out = is.foldl (copyChange xs) out := by
  induction is generalizing out with
  | nil => rfl
  | cons i rest ih =>
    obtain ⟨fresh,nodup⟩ := List.nodup_cons.mp ok.1
    rw [List.foldl_cons, List.foldl_cons, change, copyChange, same i (by simp)]
    apply ih
    · rw [Array.size_set!]
      exact ⟨nodup, fun j hj => ok.2 j (by simp [hj])⟩
    · intro j hj
      rw [Array.getElem!_set!_ne _ _ _ _ (by rintro rfl; contradiction)]
      exact same j (by simp [hj])

theorem scanCorrect (xs : Values) (w s n : Nat) (hs : 0 < s) (sz : xs.size = n*w) :
    scan change xs w s (visits w s) 0 n =
    scan (copyChange xs) xs w s (visits w s) 0 n := by
  rw [scanFold,scanFold]
  apply remaining _ _ _ _ (by simp)
  simpa [sz] using (validRows w w s 0 n hs (Nat.le_refl _)).1

theorem address (r c n w p : Nat) (hr : r < n) (hc : c < w) (hp : w ≤ p) :
    r*p ≤ r*p+c ∧ r*p+c < r*p+w ∧ r*p+c < n*p := by
  have := Nat.mul_le_mul_right p hr
  rw [Nat.succ_mul] at this
  omega

theorem alignedRow (base r w : Nat) (h : base % 16 = 0) :
    (base + r*(w+w%2)*8) % 16 = 0 := by
  rw [Nat.add_mod, h]
  have : (r*(w+w%2)) % 2 = 0 := by
    rw [Nat.mul_mod]
    have : (w+w%2) % 2 = 0 := by omega
    simp [this]
  omega

#print axioms scanCorrect
end Grid
