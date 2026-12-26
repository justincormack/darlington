-- Append to the E29 transfer proof plus the two links' actual tables.
-- Word addresses in a linear model. Caller grants writes to [out, out+n),
-- observes only the returned prefix, and consumes each group before writing.
theorem storeRewrite (a b : List (List Nat)) (va : Valid a) (vb : Valid b)
    (p : Word → Bool) (seen : List Word) (x y z w n : Word)
    (out src capacity : Nat)
    (progress : seen.length + 4 ≤ n)
    (room : out + n ≤ capacity)
    (separate : out ≤ src ∨ src + n ≤ out) :
    let strict := pack (rowWords a) p x y z w
    let wide := pack (rowWords b) p x y z w
    let cursor := out + (direct p seen).length
    strict = wide ∧
    Step p seen [x,y,z,w] strict strict.length n ∧
    Step p seen [x,y,z,w] wide 4 n ∧
    out ≤ cursor ∧ cursor + 4 ≤ out + n ∧ cursor + 4 ≤ capacity ∧
    (∀ addr, cursor ≤ addr → addr < cursor + 4 →
      ¬ (src + seen.length + 4 ≤ addr ∧ addr < src + n)) := by
  dsimp only
  have hs := transfer a va p seen x y z w n progress true
  have hw := transfer b vb p seen x y z w n progress false
  have le : (direct p seen).length ≤ seen.length := by
    clear hs hw progress
    induction seen with
    | nil => simp [direct]
    | cons hd tl ih => cases he : p hd <;> simp [direct, he] <;> omega
  have hsize : mask (p x) (p y) (p z) (p w) < 16 := by
    cases p x <;> cases p y <;> cases p z <;> cases p w <;> decide
  refine ⟨?_, hs, hw, ?_, ?_, ?_, ?_⟩
  · unfold pack
    rw [(va ⟨_,hsize⟩).2, (vb ⟨_,hsize⟩).2]
  all_goals intros; omega

#print axioms storeRewrite

#check storeRewrite linked_strict_0 linked_packed_0
  linked_strict_0_valid linked_packed_0_valid
#check storeRewrite linked_strict_32 linked_packed_32
  linked_strict_32_valid linked_packed_32_valid
