import Models27
namespace Bitmap29

-- Words are functions from low-first bit positions. All counts use signed
-- mathematical integers, with explicit reduction at the u32 boundary.
abbrev W := Fin 64 → Bool
abbrev Q := Nat × Nat
def bits (xs : List W) := xs.flatMap List.ofFn
def ones (w : W) : Int := (List.ofFn w).count true
def counts (xs : List W) := xs.map ones
def spec (xs : List W) (q : Q) : Int :=
  (((bits xs).drop q.1).take (q.2-q.1)).count true
def Valid (xs : List W) (q : Q) := q.1 ≤ q.2 ∧ q.2 ≤ 64*xs.length

theorem bit_length (xs : List W) : (bits xs).length = 64*xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    unfold bits at *
    rw [List.flatMap_cons, List.length_append, List.length_ofFn, ih, List.length_cons]
    omega

theorem full_words (xs : List W) : (counts xs).sum = ((bits xs).count true : Int) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    unfold bits counts at *
    rw [List.map_cons, List.sum_cons, ih, List.flatMap_cons, List.count_append, Int.natCast_add]
    rfl

-- Running sum starts at zero regardless of old scratch contents.
def build (xs : List W) := (counts xs).scanl (· + ·) 0
def slot (s : List Int) (i : Nat) : Int := s[i]?.getD 0

theorem scratch_size (xs : List W) : (build xs).length = xs.length + 1 := by
  simp [build, counts]

theorem running (l : List Int) (a : Int) : l.foldl (· + ·) a = a + l.sum := by
  induction l generalizing a with
  | nil => simp
  | cons x xs ih => simp [ih, Int.add_assoc]

theorem construction (xs : List W) (i : Nat) (ok : i ≤ xs.length) :
    (build xs)[i]? = some (counts (xs.take i)).sum := by
  unfold build counts
  rw [List.getElem?_scanl, ite_eq_left (by simpa using ok), running, Int.zero_add, List.map_take]

theorem entry (xs : List W) (i : Nat) (ok : i ≤ xs.length) :
    slot (build xs) i = (counts (xs.take i)).sum := by
  simp [slot, construction xs i ok]

theorem fits (xs : List W) (n : xs.length ≤ 8192) (i : Nat) (ok : i ≤ xs.length) :
    0 ≤ slot (build xs) i ∧ slot (build xs) i < 2^32 := by
  rw [entry _ _ ok, full_words]
  have h := List.count_le_length (a:=true) (l:=bits (xs.take i))
  rw [bit_length, List.length_take] at h
  omega

def correction (xs : List W) (p : Nat) : Int :=
  if p % 64 == 0 then 0 else
    (xs[p/64]?.map fun w => (((List.ofFn w).take (p%64)).count true : Int)).getD 0

theorem endpoint (xs : List W) (p : Nat) (ok : p ≤ 64*xs.length) :
    p/64 < (build xs).length ∧ (p%64 ≠ 0 → p/64 < xs.length) := by
  rw [scratch_size]
  omega

theorem aligned (xs : List W) (p : Nat) (h : p%64 = 0) : correction xs p = 0 := by
  simp [correction,h]

theorem residual (xs : List W) (p : Nat) (ok : p ≤ 64*xs.length) :
    correction xs p = (((bits (xs.drop (p/64))).take (p%64)).count true : Int) := by
  by_cases h : p%64 = 0
  · simp [aligned xs p h,h]
  · have k := (endpoint xs p ok).2 h
    rw [List.drop_eq_getElem_cons k]
    unfold correction bits
    rw [ite_eq_right (by simpa using h), List.getElem?_eq_getElem k, List.flatMap_cons,
      List.take_append_of_le_length (by rw [List.length_ofFn]; omega)]
    rfl

def rank (s : List Int) (xs : List W) (p : Nat) := slot s (p/64) + correction xs p

theorem rank_spec (xs : List W) (p : Nat) (ok : p ≤ 64*xs.length) :
    rank (build xs) xs p = (((bits xs).take p).count true : Int) := by
  have il : p/64 ≤ xs.length := by omega
  have len : (bits (xs.take (p/64))).length + p%64 = p := by
    rw [bit_length, List.length_take, Nat.min_eq_left il, Nat.div_add_mod]
  have parts : bits xs = bits (xs.take (p/64)) ++ bits (xs.drop (p/64)) := by
    rw [bits, bits, bits, ← List.flatMap_append, List.take_append_drop]
  have split : (bits xs).take p = bits (xs.take (p/64)) ++ (bits (xs.drop (p/64))).take (p%64) :=
    calc
      _ = (bits (xs.take (p/64)) ++ bits (xs.drop (p/64))).take
            ((bits (xs.take (p/64))).length + p%64) := by rw [← parts,len]
      _ = _ := List.take_length_add_append _
  rw [rank, entry _ _ il, full_words, residual xs p ok, split, List.count_append, Int.natCast_add]

def indexed (s : List Int) (xs : List W) (q : Q) :=
  rank s xs q.2 - rank s xs q.1

theorem indexed_spec (xs : List W) (q : Q) (ok : Valid xs q) :
    indexed (build xs) xs q = spec xs q := by
  have split : (bits xs).take q.2 = (bits xs).take q.1 ++ ((bits xs).drop q.1).take (q.2-q.1) :=
    calc
      _ = (bits xs).take (q.1 + (q.2-q.1)) := by rw [Nat.add_sub_of_le ok.1]
      _ = _ := List.take_add
  rw [indexed, rank_spec xs q.2 ok.2, rank_spec xs q.1 (Nat.le_trans ok.1 ok.2),
      split, List.count_append, Int.natCast_add, spec]
  omega

theorem bounded (xs : List W) (q : Q) (n : xs.length ≤ 8192) :
    0 ≤ spec xs q ∧ spec xs q < 2^32 := by
  have h := List.count_le_length (a:=true) (l:=((bits xs).drop q.1).take (q.2-q.1))
  rw [List.length_take, List.length_drop, bit_length] at h
  unfold spec
  omega

theorem rank_fits (xs : List W) (p : Nat) (ok : p ≤ 64*xs.length)
    (n : xs.length ≤ 8192) :
    0 ≤ rank (build xs) xs p ∧ rank (build xs) xs p < 2^32 := by
  rw [rank_spec _ _ ok]
  have h := List.count_le_length (a:=true) (l:=(bits xs).take p)
  rw [List.length_take, bit_length] at h
  omega

-- b0. Subtract the left correction before adding the right correction.
-- This subtraction can underflow even for valid same-word queries.
def scan (xs : List W) (q : Q) : Int :=
  let span := counts ((xs.drop (q.1/64)).take (q.2/64-q.1/64))
  ((span.sum % (2^32) - correction xs q.1) % (2^32) + correction xs q.2) % (2^32)

theorem scan_index (xs : List W) (q : Q) (ok : Valid xs q) :
    scan xs q = indexed (build xs) xs q % (2^32) := by
  obtain ⟨a,b⟩ := ok
  have hi : q.2/64 ≤ xs.length := by omega
  have lo : q.1/64 ≤ xs.length := by omega
  have split : counts (xs.take (q.2/64)) =
      counts (xs.take (q.1/64)) ++ counts ((xs.drop (q.1/64)).take (q.2/64-q.1/64)) :=
    calc
      _ = counts (xs.take (q.1/64 + (q.2/64-q.1/64))) := by rw [Nat.add_sub_of_le (by omega)]
      _ = _ := by rw [List.take_add, counts, List.map_append]; rfl
  unfold scan indexed rank
  rw [entry _ _ hi, entry _ _ lo, split, Models27.reuse]
  simp only [Int.emod_sub_emod, Int.emod_add_emod]
  congr 1
  omega

theorem scan_spec (xs : List W) (q : Q) (ok : Valid xs q) (n : xs.length ≤ 8192) :
    scan xs q = spec xs q := by
  rw [scan_index xs q ok, indexed_spec xs q ok]
  exact Int.emod_eq_of_lt (bounded xs q n).1 (bounded xs q n).2

-- Aligned endpoint and repeated-query shortcuts, conditional on dispatch.
theorem aligned_query (xs : List W) (s : List Int) (q : Q)
    (l : q.1%64 = 0) (r : q.2%64 = 0) :
    indexed s xs q = slot s (q.2/64) - slot s (q.1/64) := by
  simp [indexed,rank,aligned xs _ l,aligned xs _ r]

theorem repeat_four (xs : List W) (s : List Int) (q : Q) :
    [q,q,q,q].map (indexed s xs) = List.replicate 4 (indexed s xs q) := by rfl

def prefix_batch (xs : List W) (qs : List Q) : List Int :=
  if xs.isEmpty then List.replicate qs.length 0
  else let s := build xs; qs.map (indexed s xs)

theorem batch (xs : List W) (qs : List Q) (ok : ∀ q ∈ qs, Valid xs q)
    (n : xs.length ≤ 8192) :
    qs.map (scan xs) = qs.map (spec xs) ∧ prefix_batch xs qs = qs.map (spec xs) := by
  refine ⟨List.map_congr_left (fun q h => scan_spec xs q (ok q h) n), ?_⟩
  unfold prefix_batch
  split
  · rename_i h
    have e : xs = [] := by simpa using h
    subst xs
    have z : spec [] = fun _ => 0 := by funext q; simp [spec,bits]
    rw [z]
    clear ok
    induction qs with
    | nil => rfl
    | cons q qs ih => rw [List.length_cons, List.replicate_succ, List.map_cons, ih]
  · exact List.map_congr_left (fun q h => indexed_spec xs q (ok q h))

#print axioms batch
#print axioms fits
#print axioms rank_fits
#print axioms endpoint
#print axioms scratch_size
#print axioms aligned_query
#print axioms repeat_four
end Bitmap29
