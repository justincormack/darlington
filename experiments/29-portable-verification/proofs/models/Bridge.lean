import Spec
import Models27

namespace Bridge29

-- Additional evaluator lemmas after scoring. No extracted machine semantics.
def selected (a b c d : Bool) := (List.range 4).filter fun i => [a,b,c,d][i]!
theorem rows (a b c d : Bool) :
    let m := mask a b c d
    m < 16 ∧
    indices m = (selected a b c d).map (fun i => (2*i,2*i+1)) ∧
    bytes m = selected a b c d ∧ dword m = selected a b c d ∧
    (selected a b c d).length = a.toNat+b.toNat+c.toNat+d.toNat := by
  cases a <;> cases b <;> cases c <;> cases d <;> decide

theorem parity (x : Nat) : evenWord x = (x%2 == 0) := by
  unfold evenWord oddWord
  by_cases h : x%2 = 0
  · simp [h]
  · simp [show x%2 = 1 by omega]

theorem row_spec (p : Word → Bool) (x y z w : Word) :
    let out := [x,y,z,w].filter p
    pack bytes p x y z w = out ∧ pack dword p x y z w = out ∧
    out.length = (p x).toNat+(p y).toNat+(p z).toNat+(p w).toNat := by
  obtain ⟨_,_,hb,hd,hlen⟩ := rows (p x) (p y) (p z) (p w)
  dsimp only [pack]
  rw [hb, hd, ← Models27.four]
  exact ⟨rfl,rfl,(List.length_map _).trans hlen⟩

-- Native blend contributes zero for a rejected lane. Four running sums need
-- only agree after horizontal addition modulo 2^64.
def lane (p : Word → Bool) (x : Word) := if p x then x else 0

theorem contributions (p : Word → Bool) (x y z w : Word) :
    lane p x + lane p y + lane p z + lane p w = ([x,y,z,w].filter p).sum := by
  simp only [lane, List.filter_cons, List.filter_nil]
  cases p x <;> cases p y <;> cases p z <;> cases p w <;> simp [Nat.add_assoc]

theorem accumulate (p : Word → Bool) (x y z w a b c d : Word) :
    total [(a + lane p x) % 2^64, (b + lane p y) % 2^64,
           (c + lane p z) % 2^64, (d + lane p w) % 2^64] =
    (total [a,b,c,d] + total (pack bytes p x y z w)) % 2^64 := by
  rw [(row_spec p x y z w).1]
  simp only [total,List.sum_cons,List.sum_nil,Nat.add_zero,← contributions]
  rw [← Nat.add_mod, Nat.add_mod ((a + lane p x) % 2^64), Nat.mod_mod,
      Nat.add_mod ((b + lane p y) % 2^64), Nat.mod_mod, ← Nat.add_mod (c + lane p z),
      ← Nat.add_mod (b + lane p y), ← Nat.add_mod]
  congr 1
  ac_rfl

-- The next step starts with committed output for precisely the words seen.
theorem direct_model (p : Word → Bool) (xs : List Word) : direct p xs = xs.filter p := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [direct,List.filter_cons,ih]

-- Group decomposition is an input to this relation. Each edge records
-- the committed words and the actual number of consecutive writes.
inductive Walk (p : Word → Bool) (n : Nat) :
    List Word → List Word → Nat → Nat → Nat → Prop where
  | empty : Walk p n [] [] 0 0 0
  | next {seen xs kept out : List Word} {width count sum endPos : Nat}
      (prior : Walk p n seen out count sum endPos)
      (step : Step p seen xs kept width n) :
      Walk p n (seen ++ xs) (out ++ kept) (count + kept.length)
        ((sum + total kept) % 2^64) (max (count + width) endPos)

theorem walk_ok {p n input out count sum endPos}
    (h : Walk p n input out count sum endPos) :
    out = input.filter p ∧ count = out.length ∧ sum = total out ∧ endPos ≤ n := by
  induction h with
  | empty => exact ⟨rfl,rfl,rfl,Nat.zero_le _⟩
  | next _ step ih =>
      obtain ⟨order,c,s,cap⟩ := ih
      rw [← direct_model] at order
      rw [s,c,order]
      exact ⟨step.1,List.length_append.symm,by rw [step.1]; exact step.2.2.1,
        Nat.max_le.mpr ⟨step.2.2.2.2,cap⟩⟩

theorem strict_suffix (seen xs rest : List Word) (width : Nat)
    (h : Protected seen xs width) :
    (direct oddWord seen).length + width ≤ ((seen ++ xs ++ rest).filter oddWord).length := by
  rw [List.filter_append, List.length_append]
  exact Nat.le_trans h (Nat.le_add_right _ _)

theorem retired : ¬ Protected [] [0] 1 ∧ ¬ Protected [] [0,2,4,6] 4 := by unfold Protected; decide

#print axioms row_spec
#print axioms parity
#print axioms accumulate
#print axioms walk_ok
#print axioms strict_suffix
#print axioms retired
end Bridge29
