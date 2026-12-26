-- Append to the frozen Step model and the checked cold E1 submission.
-- Each decoded index has the low three bits consumed by vpermd.
def rowWords (table : List (List Nat)) (m : Nat) : List Nat :=
  let row := table[m]!
  (List.range (indices m).length).map fun i =>
    let lo := row[2*i]! % 8
    let hi := row[2*i+1]! % 8
    if lo % 2 = 0 ∧ hi = lo+1 then lo / 2 else 4

def Valid (table : List (List Nat)) :=
  ∀ m : Fin 16, (table[m.val]!).length = 8 ∧ rowWords table m.val = bytes m.val

theorem transfer (table : List (List Nat)) (ok : Valid table)
    (p : Word → Bool) (seen : List Word) (x y z w n : Nat)
    (h : seen.length + 4 ≤ n) (strict : Bool) :
    let kept := pack (rowWords table) p x y z w
    Step p seen [x,y,z,w] kept (if strict then kept.length else 4) n := by
  have small : mask (p x) (p y) (p z) (p w) < 16 := by
    cases p x <;> cases p y <;> cases p z <;> cases p w <;> decide
  have eq : pack (rowWords table) p x y z w = pack bytes p x y z w := by
    unfold pack
    rw [(ok ⟨_, small⟩).2]
  dsimp only
  rw [eq]
  apply block_step _ h
  have orig := packed_block p x y z w
  cases strict
  · exact orig
  · exact ⟨orig.1, Nat.le_refl _, Nat.le_trans orig.2.1 orig.2.2⟩
