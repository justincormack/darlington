import Sparse.Core
namespace Sparse

theorem write_size (xs out : Values) (is : List Nat) :
    (writeFrom xs out is).size = out.size := by
  induction is generalizing out with
  | nil => rfl
  | cons i rest ih => rw [writeFrom, ih, Array.size_set!]

theorem current_size (out : Values) (is : List Nat) :
    (current out is).size = out.size := by
  induction is generalizing out with
  | nil => rfl
  | cons i rest ih => rw [current, ih, Array.size_set!]

theorem snapshot_size (xs : Values) (is : List Nat) :
    (snapshot xs is).size = xs.size := write_size xs xs is

def Valid (n : Nat) (is : List Nat) := is.Nodup ∧ ∀ i ∈ is, i < n

theorem remaining (xs out : Values) (is : List Nat) (ok : Valid out.size is)
    (same : ∀ i ∈ is, out[i]! = xs[i]!) :
    current out is = writeFrom xs out is := by
  induction is generalizing out with
  | nil => rfl
  | cons i rest ih =>
    obtain ⟨fresh, nodup⟩ := List.nodup_cons.mp ok.1
    rw [current, writeFrom, same i (by simp)]
    apply ih
    · rw [Array.size_set!]
      exact ⟨nodup, fun j hj => ok.2 j (by simp [hj])⟩
    · intro j hj
      rw [Array.getElem!_set!_ne _ _ _ _ (by rintro rfl; contradiction)]
      exact same j (by simp [hj])

theorem equivalent (xs : Values) (is : List Nat) (ok : Valid xs.size is) :
    current xs is = snapshot xs is := remaining xs xs is ok (by simp)

theorem stride_valid (n : Nat) : Valid n (stride16 n) := by
  refine ⟨List.nodup_range' 16 (by decide), ?_⟩
  intro j hj
  obtain ⟨i, hi, rfl⟩ := List.mem_range'.mp hj
  omega

theorem fixed (xs : Values) :
    current xs (stride16 xs.size) = snapshot xs (stride16 xs.size) :=
  equivalent xs _ (stride_valid _)

#print axioms fixed
#print axioms current_size
#print axioms snapshot_size
end Sparse
