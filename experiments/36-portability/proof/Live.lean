import Model

namespace ExactSum.Live

structure Acc where
  buf : Mem
  span : Nat

def num (s : Acc) := value s.buf s.span

/-- The patch preserves the old prefix, zeroes only the gap and leaves the suffix. -/
def extend (s : Acc) (n : Nat) := (Patch.mk n (pad s.buf s.span)).apply s.buf

/-- Rust masks the increment in the extension loop. -/
theorem extend_mask {i m : Nat} (hi : i < m) (hm : m ≤ limit) :
    ((i + 1) &&& 8191) = i + 1 := by
  change ((i + 1) &&& (2^13 - 1)) = i + 1
  rw [Nat.and_two_pow_sub_one_eq_mod]
  exact Nat.mod_eq_of_lt (Nat.lt_of_le_of_lt (Nat.le_trans hi hm) (by decide))

def append (t : State) (n : Nat) : Acc :=
  if t.carry = 0 then ⟨t.out, n⟩
  else ⟨fun j => if j = n then ⟨1, by decide⟩ else t.out j, n+1⟩

def add (s : Acc) (x : Input) : Acc :=
  if x.len = 0 then s else
    let n := max s.span x.len
    let a := extend s n
    append (worker a x.buf a x.len n) n

structure Grows (s t : Acc) (v : Nat) : Prop where
  mono : s.span ≤ t.span
  fits : t.span ≤ width
  exactSum : num t = num s + v
  frame : ∀ j, t.span ≤ j → t.buf j = s.buf j

theorem add_correct {s : Acc} {x : Input} (hs : s.span ≤ width)
    (hx : x.len ≤ width) (budget : num s + x.num < scale width) :
    Grows s (add s x) x.num := by
  unfold add
  split
  · next hz => exact ⟨Nat.le_refl _, hs, by simp [Input.num, hz, value], fun _ _ => rfl⟩
  let n := max s.span x.len
  let a := extend s n
  let t := worker a x.buf a x.len n
  have sn : s.span ≤ n := Nat.le_max_left _ _
  have nw : n ≤ width := by unfold n; omega
  have r : Result a x.buf a x.len n t := worker_correct _ _ _ (Nat.le_max_right _ _)
  have av : value a n = num s :=
    (Patch.live ⟨n, pad s.buf s.span⟩ s.buf).trans (pad_value _ sn)
  have eq : value t.out n + scale n * t.carry = num s + x.num := r.sum.trans (by rw [av]; rfl)
  have tail : ∀ j, n ≤ j → t.out j = s.buf j :=
    fun j hj => (r.suffix j hj).trans (Patch.suffix ⟨n, pad s.buf s.span⟩ s.buf j hj)
  change Grows s (append t n) x.num
  unfold append
  split
  · next hz =>
    rw [hz, Nat.mul_zero, Nat.add_zero] at eq
    exact ⟨sn, nw, eq, tail⟩
  · next hn =>
    have one : t.carry = 1 := by have := r.bit; omega
    rw [one, Nat.mul_one] at eq
    have room : n < width := by
      apply Nat.lt_of_not_ge
      intro h
      have := scale_mono h
      omega
    refine ⟨Nat.le_succ_of_le sn, room, ?_, fun j hj => ?_⟩
    · simp only [num, value, ite_true, Nat.mul_one]
      refine Eq.trans ?_ eq
      exact congrArg (· + scale n) (value_eq (fun j hj => ite_eq_right (by omega)))
    · change n+1 ≤ j at hj
      exact (ite_eq_right (show ¬ j = n by omega)).trans (tail j (by omega))

theorem fold_correct {xs : List Input} {s : Acc} (hs : s.span ≤ width)
    (hx : ∀ x ∈ xs, x.len ≤ width) (budget : num s + sum xs < scale width) :
    Grows s (xs.foldl add s) (sum xs) := by
  induction xs generalizing s with
  | nil => exact ⟨Nat.le_refl _, hs, rfl, fun _ _ => rfl⟩
  | cons x xs ih =>
    rw [sum_cons] at budget ⊢
    have a := add_correct hs (hx x (by simp)) (by omega)
    have b := ih a.fits (fun y hy => hx y (by simp [hy])) (by rw [a.exactSum]; omega)
    exact ⟨Nat.le_trans a.mono b.mono, b.fits, b.exactSum.trans (by rw [a.exactSum, Nat.add_assoc]),
      fun j hj => (b.frame j hj).trans (a.frame j (Nat.le_trans b.mono hj))⟩

/-- Scratch denotes the final view of the allowed region, including its untouched tail. -/
def publish (c : Nat) (t : Acc) : Reply :=
  let n := trim t.buf t.span
  if n ≤ c then ⟨n, ⟨n,t.buf⟩, ⟨width,t.buf⟩⟩ else ⟨tooSmall,skip,⟨width,t.buf⟩⟩

theorem publish_correct (c : Nat) (t : Acc) : Output c (num t) (publish c t) := by
  have h := canonical t.buf t.span
  unfold Output num publish
  dsimp only
  split
  · next ok =>
    rw [ite_eq_left ((h.2.2 c).mp ok)]
    exact ⟨rfl, rfl, ok, h.2.2, fun old =>
      ⟨(Patch.live ⟨trim t.buf t.span,t.buf⟩ old).trans h.2.1,
        Patch.suffix ⟨trim t.buf t.span,t.buf⟩ old⟩⟩
  · next bad =>
    rw [ite_eq_right (mt (h.2.2 c).mpr bad)]
    exact ⟨rfl,rfl,rfl⟩

theorem from_live (c : Nat) {xs : List Input} {s : Acc} (hs : s.span ≤ limit)
    (hx : ∀ x ∈ xs, x.len ≤ limit) (hc : xs.length ≤ limit) :
    Grows s (xs.foldl add s) (sum xs) ∧
    Output c (num s + sum xs) (publish c (xs.foldl add s)) := by
  let first : Input := ⟨s.buf, s.span, limit⟩
  have all : ∀ x ∈ first :: xs, x.len ≤ limit := by
    intro x h
    rcases List.mem_cons.mp h with rfl | h
    · exact hs
    · exact hx x h
  have budget := sufficient all (by
    rw [List.length_cons]
    exact Nat.lt_of_le_of_lt (Nat.succ_le_succ hc) (show limit+1 < base by decide))
  rw [sum_cons] at budget
  have g := fold_correct (s := s) (Nat.le_succ_of_le hs)
    (fun x h => Nat.le_succ_of_le (hx x h)) budget
  exact ⟨g, by rw [← g.exactSum]; exact publish_correct _ _⟩

end ExactSum.Live

#print axioms ExactSum.Live.extend_mask
#print axioms ExactSum.Live.from_live
