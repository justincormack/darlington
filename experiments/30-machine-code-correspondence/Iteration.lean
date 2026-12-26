import Bridge
-- INSERT

namespace Iteration30

-- An arbitrary committed prefix grows by independently selected groups.
-- The trace records the largest end of any four-slot store.
inductive Groups (t : List (List Nat)) (n : Nat) :
    List Word → List Word → Nat → Nat → Nat → Nat → Prop where
  | start (seen : List Word) (h : seen.length ≤ n) :
    Groups t n seen (direct oddWord seen) (direct oddWord seen).length
      (total (direct oddWord seen)) 0 0
  | push {seen out : List Word} {c s e k : Nat}
      (prior : Groups t n seen out c s e k) (x y z w : Word)
      (room : seen.length + 4 ≤ n) :
    Groups t n (seen ++ [x,y,z,w]) (out ++ (pack (rowWords t) oddWord x y z w)) (c + (pack (rowWords t) oddWord x y z w).length)
      ((s + total (pack (rowWords t) oddWord x y z w)) % (2^64)) (max e (c+4)) (k+4)

theorem iteration {t n seen out c s e k} (ok : Valid t)
    (g : Groups t n seen out c s e k) :
    out = seen.filter oddWord ∧ c = out.length ∧ s = total out ∧
    e ≤ n ∧ k % 4 = 0 := by
  induction g with
  | start => simp [Bridge29.direct_model]
  | @push seen out c s e k prior x y z w room ih =>
    obtain ⟨order, cnt, sm, bound, multiple⟩ := ih
    have step := transfer t ok oddWord seen x y z w n room false
    simp only [Bool.false_eq_true, ↓reduceIte] at step
    rw [← Bridge29.direct_model] at order
    rw [sm, cnt, order]
    exact ⟨step.1, (List.length_append).symm, by rw [step.1]; exact step.2.2.1,
      Nat.max_le.mpr ⟨bound, step.2.2.2.2⟩, by omega⟩

#print axioms iteration
end Iteration30
