import Engine

theorem isPower (c : Nat) : eligible c = true ↔ ∃ k : Nat, c = 2 ^ k := by
  simp only [eligible, decide_eq_true_eq]
  constructor
  · exact fun h => ⟨_,h⟩
  · rintro ⟨k,rfl⟩; rw [Nat.log2_two_pow]

def Addr (c : Nat) (f : Nat → Nat) := ∀ j, j < c+c → f j = wrap c j

theorem maskOk (c : Nat) (h : eligible c = true) : Addr c (mask c) := by
  obtain ⟨k,rfl⟩ := (isPower c).mp h
  intro j hj
  rw [mask,Nat.and_two_pow_sub_one_eq_mod,wrap]
  split
  · exact Nat.mod_eq_of_lt (by omega)
  · rw [Nat.mod_eq_sub_mod (by omega),Nat.mod_eq_of_lt (by omega)]

structure Store {S : Type} (c : Nat) (ok : S → Prop)
    (get : S → Nat → Nat) (put : S → Nat → Nat → S) : Prop where
  closed : ∀ a i x, ok a → i < c → ok (put a i x)
  update : ∀ a i j x, ok a → i < c → j < c →
    get (put a i x) j = if i = j then x else get a j

theorem flatOk (c : Nat) : Store c (fun a => a.size = c) rd wr := by
  constructor
  · intros; simp_all [wr]
  · intro a i j x h hi hj
    simp [rd,wr,Array.getElem?_setIfInBounds,h,hi]
    split <;> simp_all

theorem blockOk (c k : Nat) :
    Store c (fun a => a.1.size = k ∧ a.2.size = c-k) (br k) (bw k) := by
  constructor
  · intro a i x ok hi
    simp only [bw,wr]; split <;> simp [ok]
  · intro a i j x ok hi hj
    unfold br bw
    by_cases ei : i < k <;> by_cases ej : j < k <;> simp [ei,ej]
    · exact (flatOk k).update _ _ _ _ ok.1 ei ej
    · omega
    · omega
    · rw [(flatOk (c-k)).update _ _ _ _ ok.2 (by omega) (by omega)]
      split <;> split <;> omega
