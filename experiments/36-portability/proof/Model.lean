import Std

/- Little-endian buffer model for the exact-sum contract.
   An index outside a live range is padding in the mathematical space.
   Only the guards below authorize dependence on any buffer contents. -/
namespace ExactSum

def base : Nat := 2^64
theorem base_pos : 0 < base := by decide
abbrev Word := Fin base
abbrev Mem := Nat → Word
def zero : Word := ⟨0, base_pos⟩
def scale (k : Nat) := base ^ k
theorem scale_pos (k : Nat) : 0 < scale k := Nat.pow_pos base_pos
theorem scale_succ (k : Nat) : scale (k+1) = scale k * base := Nat.pow_succ _ _
theorem scale_mono {i j : Nat} (h : i ≤ j) : scale i ≤ scale j :=
  Nat.pow_le_pow_right base_pos h

def value (a : Mem) : Nat → Nat
  | 0 => 0
  | i+1 => value a i + scale i * (a i).val

theorem bound (a : Mem) (k : Nat) : value a k < scale k := by
  induction k with
  | zero => exact Nat.zero_lt_one
  | succ k ih =>
    rw [value, scale_succ]
    have h := Nat.mul_le_mul_left (scale k) (show (a k).val + 1 ≤ base from (a k).isLt)
    rw [Nat.mul_add, Nat.mul_one] at h
    omega

theorem value_eq {a d : Mem} {k : Nat} (h : ∀ i, i < k → a i = d i) :
    value a k = value d k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [value, value, h k (by omega), ih (fun i hi => h i (by omega))]

def pad (b : Mem) (m i : Nat) : Word := if i < m then b i else zero

theorem pad_value (b : Mem) {m n : Nat} (h : m ≤ n) : value (pad b m) n = value b m := by
  induction n with
  | zero => have : m = 0 := by omega
            subst m; rfl
  | succ i ih =>
    by_cases hi : m ≤ i
    · rw [value, ih hi, show pad b m i = zero from ite_eq_right (by omega)]
      simp [zero]
    · have : m = i+1 := by omega
      subst m
      exact value_eq (fun j hj => ite_eq_left hj)

structure State where
  out : Mem
  carry : Nat

def total (a b : Mem) (m i : Nat) (s : State) :=
  (a i).val + (pad b m i).val + s.carry

def step (a b : Mem) (m i : Nat) (s : State) : State :=
  let t := total a b m i s
  ⟨fun j => if j = i then ⟨t % base, Nat.mod_lt _ base_pos⟩ else s.out j, t / base⟩

/-- A single machine iteration is required to establish exactly this relation. -/
structure Iter (a b : Mem) (m i : Nat) (s t : State) : Prop where
  write : (t.out i).val = total a b m i s % base
  next : t.carry = total a b m i s / base
  frame : ∀ j, j ≠ i → t.out j = s.out j

theorem step_iter (a b : Mem) (m i : Nat) (s : State) : Iter a b m i s (step a b m i s) :=
  ⟨by simp [step], rfl, fun _ h => ite_eq_right h⟩

structure Inv (a b d : Mem) (m i : Nat) (s : State) : Prop where
  bit : s.carry ≤ 1
  sum : value s.out i + scale i * s.carry = value a i + value (pad b m) i
  unread : ∀ j, i ≤ j → s.out j = d j

theorem entry (a b d : Mem) (m : Nat) : Inv a b d m 0 ⟨d,0⟩ :=
  ⟨Nat.zero_le _, by simp [value], fun _ _ => rfl⟩

theorem advance {a b d : Mem} {m i : Nat} {s t : State}
    (h : Inv a b d m i s) (r : Iter a b m i s t) : Inv a b d m (i+1) t := by
  refine ⟨?_, ?_, fun j hj => (r.frame j (by omega)).trans (h.unread j (by omega))⟩
  · rw [r.next]
    apply Nat.le_of_lt_succ
    apply (Nat.div_lt_iff_lt_mul (y := 2) base_pos).mpr
    have hx := (a i).isLt
    have hy := (pad b m i).isLt
    have hc := h.bit
    unfold total
    omega
  · have before : value t.out i = value s.out i :=
      value_eq (fun j hj => r.frame j (by omega))
    rw [value, before, r.write, scale_succ, r.next, Nat.mul_assoc, Nat.add_assoc,
        ← Nat.mul_add, Nat.mod_add_div, value, value]
    unfold total
    rw [Nat.mul_add, Nat.mul_add]
    have := h.sum
    omega

theorem alias_iter {a b : Mem} {m i : Nat} {s t : State}
    (h : Inv a b a m i s) (r : Iter s.out b m i s t) : Iter a b m i s t := by
  have he : total s.out b m i s = total a b m i s := by
    unfold total
    rw [h.unread i (by omega)]
  exact ⟨r.write.trans (by rw [he]), r.next.trans (by rw [he]), r.frame⟩

theorem progress {m n i : Nat} (hi : i < n) :
    i+1 ≤ n ∧ n-(i+1) < n-i ∧ ((i < m ∧ i+1 ≤ m) ∨ (m ≤ i ∧ m ≤ i+1)) := by
  omega

/-- Parameterized by the states at the actual loop cutpoints. -/
theorem trace {a b d : Mem} {m n : Nat} {states : Nat → State}
    (start : states 0 = ⟨d,0⟩)
    (localStep : ∀ i, i < n →
      Iter a b m i (states i) (states (i+1)) ∨
      (d = a ∧ Iter (states i).out b m i (states i) (states (i+1)))) :
    ∀ k, k ≤ n → Inv a b d m k (states k) := by
  intro k hk
  induction k with
  | zero => rw [start]; exact entry _ _ _ _
  | succ i ih =>
    have prev := ih (by omega)
    apply advance prev
    rcases localStep i hk with r | ⟨rfl, r⟩
    · exact r
    · exact alias_iter prev r

structure Result (a b d : Mem) (m n : Nat) (s : State) : Prop where
  bit : s.carry ≤ 1
  sum : value s.out n + scale n * s.carry = value a n + value b m
  suffix : ∀ j, n ≤ j → s.out j = d j

theorem finish {a b d : Mem} {m n : Nat} {s : State}
    (h : Inv a b d m n s) (hm : m ≤ n) : Result a b d m n s :=
  ⟨h.bit, by rw [h.sum, pad_value b hm], h.unread⟩

/-- Total by structural recursion. The last parameter counts completed iterations. -/
def worker (a b d : Mem) (m : Nat) : Nat → State
  | 0 => ⟨d,0⟩
  | i+1 => step a b m i (worker a b d m i)

theorem worker_correct (a b d : Mem) {m n : Nat} (hm : m ≤ n) :
    Result a b d m n (worker a b d m n) := by
  apply finish _ hm
  exact trace (n := n) (states := worker a b d m) rfl
    (fun i _ => Or.inl (step_iter a b m i _)) n (by omega)

theorem Result.parts {a b d : Mem} {m n : Nat} {s : State}
    (h : Result a b d m n s) :
    value s.out n = (value a n + value b m) % scale n ∧
    s.carry = (value a n + value b m) / scale n := by
  rw [← h.sum, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt (bound _ _),
      Nat.add_mul_div_left _ _ (scale_pos _), Nat.div_eq_of_lt (bound _ _), Nat.zero_add]
  exact ⟨rfl,rfl⟩

/- Word memory indexed by aligned byte addresses, using mathematical address
   arithmetic under the region preconditions. No byte decoder or ISA here. -/
def addr (p i : Nat) := p + 8*i
def view (heap : Mem) (p i : Nat) := heap (addr p i)

theorem no_wrap {p i n : Nat} (safe : p + 8*n ≤ base) (hi : i < n) :
    addr p i + 7 < base ∧ 8*i < base ∧ i+1 < base := by
  unfold addr
  omega

def Separate (p n q m : Nat) : Prop :=
  ∀ i, i < n → ∀ j, j < m → addr p i ≠ addr q j

def Frame (d n : Nat) (old new : Mem) : Prop :=
  ∀ p, (∀ j, j < n → p ≠ addr d j) → new p = old p

def projected (heap : Nat → Mem) (carry : Nat → Nat) (d i : Nat) : State :=
  ⟨view (heap i) d, carry i⟩

/-- Single-step contract expressed in terms of the *current* heap.
    In particular the two arguments of total denote pre-store reads. -/
structure Store (a b d m i : Nat) (heap : Nat → Mem) (carry : Nat → Nat) : Prop where
  write : (heap (i+1) (addr d i)).val =
    total (view (heap i) a) (view (heap i) b) m i (projected heap carry d i) % base
  next : carry (i+1) =
    total (view (heap i) a) (view (heap i) b) m i (projected heap carry d i) / base
  frame : ∀ p, p ≠ addr d i → heap (i+1) p = heap i p

theorem address_trace {a b d m n : Nat} {heap : Nat → Mem} {carry : Nat → Nat}
    (hm : m ≤ n) (ha : a = d ∨ Separate a n d n) (hb : Separate b m d n)
    (start : carry 0 = 0)
    (localStep : ∀ i, i < n → carry i ≤ 1 → Store a b d m i heap carry) :
    Result (view (heap 0) a) (view (heap 0) b) (view (heap 0) d) m n
      (projected heap carry d n) ∧ Frame d n (heap 0) (heap n) := by
  suffices all : ∀ k, k ≤ n →
      Inv (view (heap 0) a) (view (heap 0) b) (view (heap 0) d) m k
        (projected heap carry d k) ∧ Frame d k (heap 0) (heap k) by
    obtain ⟨h,f⟩ := all n (Nat.le_refl _)
    exact ⟨finish h hm, f⟩
  intro k hk
  induction k with
  | zero =>
    rw [projected, start]
    exact ⟨entry _ _ _ _, fun _ _ => rfl⟩
  | succ i ih =>
    obtain ⟨h,f⟩ := ih (by omega)
    have r := localStep i hk h.bit
    have ra : view (heap i) a i = view (heap 0) a i := by
      apply f
      intro j hj
      rcases ha with rfl | sep
      · unfold addr; omega
      · exact sep i hk j (by omega)
    have rb : pad (view (heap i) b) m i = pad (view (heap 0) b) m i := by
      unfold pad
      split
      · next hi => exact f _ (fun j hj => hb i hi j (by omega))
      · rfl
    have update := r.write
    have next := r.next
    unfold total at update next
    rw [ra,rb] at update next
    refine ⟨advance h ⟨update, next, ?_⟩, ?_⟩
    · intro j hj
      exact r.frame (addr d j) (by unfold addr; omega)
    · intro p hp
      exact (r.frame p (hp i (by omega))).trans (f p (fun j hj => hp j (by omega)))

/-- Uniqueness permits substituting another implementation into the fold once
    it has the worker postcondition, including the untouched suffix. -/
theorem value_injective {a b : Mem} {n : Nat} (h : value a n = value b n) :
    ∀ i, i < n → a i = b i := by
  induction n with
  | zero => intro i hi; omega
  | succ n ih =>
    rw [value,value] at h
    have hd := congrArg (fun x => x / scale n) h
    simp only [Nat.add_mul_div_left _ _ (scale_pos n), Nat.div_eq_of_lt (bound _ n),
      Nat.zero_add] at hd
    intro i hi
    by_cases he : i = n
    · subst i; exact Fin.ext hd
    · rw [hd] at h
      exact ih (Nat.add_right_cancel h) i (by omega)

theorem Result.eq_worker {a b d : Mem} {m n : Nat} {s : State}
    (h : Result a b d m n s) (hm : m ≤ n) : s = worker a b d m n := by
  have hw := worker_correct a b d hm
  have he : s.out = (worker a b d m n).out := by
    funext i
    by_cases hi : i < n
    · exact value_injective (h.parts.1.trans hw.parts.1.symm) i hi
    · exact (h.suffix i (by omega)).trans (hw.suffix i (by omega)).symm
  have hc := h.parts.2.trans hw.parts.2.symm
  exact (congrArg (fun d => State.mk d s.carry) he).trans (congrArg (State.mk _) hc)

def trim (a : Mem) : Nat → Nat
  | 0 => 0
  | i+1 => if (a i).val = 0 then trim a i else i+1

/-- Removing high zeros gives a minimal length even for all-zero and empty inputs. -/
theorem canonical (a : Mem) (n : Nat) :
    trim a n ≤ n ∧ value a (trim a n) = value a n ∧
    ∀ k, trim a n ≤ k ↔ value a n < scale k := by
  induction n with
  | zero =>
    exact ⟨Nat.le_refl _, rfl, fun k => iff_of_true (Nat.zero_le _) (scale_pos k)⟩
  | succ i ih =>
    rw [trim]
    split
    · next h =>
      rw [value, h, Nat.mul_zero, Nat.add_zero]
      exact ⟨by omega, ih.2⟩
    · next h =>
      refine ⟨Nat.le_refl _, rfl, fun k => ⟨fun hk =>
        Nat.lt_of_lt_of_le (bound _ _) (scale_mono hk), fun hk => ?_⟩⟩
      by_cases hki : k ≤ i
      · have h1 := scale_mono hki
        have h2 := Nat.le_mul_of_pos_right (scale i) (show 0 < (a i).val by omega)
        rw [value] at hk
        omega
      · omega

def compareHigh (a b : Mem) : Nat → Ordering
  | 0 => .eq
  | i+1 => match compare (a i).val (b i).val with
    | .eq => compareHigh a b i
    | ord => ord

theorem dominant {a b : Mem} {i : Nat} (h : (a i).val < (b i).val) :
    value a (i+1) < value b (i+1) := by
  have hm := Nat.mul_le_mul_left (scale i) h
  rw [Nat.mul_succ] at hm
  have := bound a i
  rw [value, value]
  omega

theorem compareHigh_correct (a b : Mem) (n : Nat) :
    compareHigh a b n = compare (value a n) (value b n) := by
  induction n with
  | zero => rfl
  | succ i ih =>
    rw [compareHigh]
    cases h : compare (a i).val (b i).val with
    | lt => exact (Nat.compare_eq_lt.mpr (dominant (Nat.compare_eq_lt.mp h))).symm
    | gt => exact (Nat.compare_eq_gt.mpr (dominant (Nat.compare_eq_gt.mp h))).symm
    | eq =>
      rw [value, value, Nat.compare_eq_eq.mp h]
      simp only [ih]
      cases hh : compare (value a i) (value b i) with
      | lt => exact (Nat.compare_eq_lt.mpr (Nat.add_lt_add_right (Nat.compare_eq_lt.mp hh) _)).symm
      | gt => exact (Nat.compare_eq_gt.mpr (Nat.add_lt_add_right (Nat.compare_eq_gt.mp hh) _)).symm
      | eq => rw [Nat.compare_eq_eq.mp hh]; exact (Nat.compare_eq_eq.mpr rfl).symm

def compareWords (a b : Mem) (n m : Nat) :=
  compareHigh (pad a n) (pad b m) (max n m)

theorem compareWords_correct (a b : Mem) (n m : Nat) :
    compareWords a b n m = compare (value a n) (value b m) := by
  rw [compareWords, compareHigh_correct, pad_value a (Nat.le_max_left _ _),
      pad_value b (Nat.le_max_right _ _)]

structure Input where
  buf : Mem
  len : Nat
  cap : Nat

def Input.num (x : Input) := value x.buf x.len

def sum (xs : List Input) := (xs.map Input.num).sum

theorem sum_cons (x : Input) (xs : List Input) : sum (x :: xs) = x.num + sum xs := by
  simp [sum]

def addInto (w : Nat) (s : Mem) (x : Input) := (worker s x.buf s x.len w).out

def batch (w : Nat) (s : Mem) (xs : List Input) := xs.foldl (addInto w) s

theorem fits {w : Nat} {s : Mem} {x : Input} (hw : x.len ≤ w)
    (h : value s w + x.num < scale w) :
    (worker s x.buf s x.len w).carry = 0 ∧
    value (addInto w s x) w = value s w + x.num ∧
    ∀ j, w ≤ j → addInto w s x j = s j := by
  have r := worker_correct s x.buf s hw
  exact ⟨r.parts.2.trans (Nat.div_eq_of_lt h), r.parts.1.trans (Nat.mod_eq_of_lt h), r.suffix⟩

/-- The fold invariant holds for arbitrary initial contents. The bound on the
    eventual sum suffices for every intermediate, including carry elimination. -/
theorem batch_correct {w : Nat} {s : Mem} {xs : List Input}
    (hw : ∀ x ∈ xs, x.len ≤ w) (h : value s w + sum xs < scale w) :
    value (batch w s xs) w = value s w + sum xs ∧
    ∀ j, w ≤ j → batch w s xs j = s j := by
  induction xs generalizing s with
  | nil => exact ⟨rfl, fun _ _ => rfl⟩
  | cons x xs ih =>
    rw [sum_cons, ← Nat.add_assoc] at h ⊢
    have r := fits (s := s) (hw x (by simp)) (by omega)
    have rest := ih (s := addInto w s x) (fun y hy => hw y (by simp [hy])) (by rw [r.2.1]; exact h)
    exact ⟨rest.1.trans (by rw [r.2.1]), fun j hj => (rest.2 j hj).trans (r.2.2 j hj)⟩

theorem sum_bound {k : Nat} {xs : List Input} (h : ∀ x ∈ xs, x.len ≤ k) :
    sum xs ≤ scale k * xs.length := by
  induction xs with
  | nil => simp [sum]
  | cons x xs ih =>
    have tail := ih (fun y hy => h y (by simp [hy]))
    have hd : x.num < scale k :=
      Nat.lt_of_lt_of_le (bound _ _) (scale_mono (h x (by simp)))
    rw [sum_cons, List.length_cons, Nat.mul_succ]
    omega

theorem sufficient {k : Nat} {xs : List Input} (h : ∀ x ∈ xs, x.len ≤ k)
    (hc : xs.length < base) : sum xs < scale (k+1) := by
  rw [scale_succ]
  exact Nat.lt_of_le_of_lt (sum_bound h) (Nat.mul_lt_mul_of_pos_left hc (scale_pos _))

theorem initial_batch {k : Nat} {x : Input} {xs : List Input}
    (hx : x.len ≤ k) (h : ∀ y ∈ xs, y.len ≤ k) (hc : xs.length + 1 < base) :
    value (batch (k+1) (pad x.buf x.len) xs) (k+1) = x.num + sum xs := by
  have hh : ∀ y ∈ x :: xs, y.len ≤ k := by
    intro y hy
    rcases List.mem_cons.mp hy with rfl | hy
    · exact hx
    · exact h y hy
  have hs := sufficient hh hc
  rw [sum_cons] at hs
  have hp : value (pad x.buf x.len) (k+1) = x.num := pad_value _ (by omega)
  rw [(batch_correct (fun y hy => Nat.le_succ_of_le (h y hy)) (by rw [hp]; exact hs)).1, hp]

def limit := 4096
def width := limit + 1
def badMeta := base - 1
def badScratch := base - 2
def tooSmall := base - 3
theorem statuses : width < tooSmall ∧ tooSmall < badScratch ∧ badScratch < badMeta ∧
    badMeta < base := by decide

def blank : Mem := fun _ => zero

theorem blank_value (n : Nat) : value blank n = 0 := by
  induction n with
  | zero => rfl
  | succ i ih => simp [value, ih, blank, zero]

/-- A store request commits exactly this many low words. -/
structure Patch where
  count : Nat
  src : Mem

def Patch.apply (p : Patch) (old : Mem) : Mem :=
  fun i => if i < p.count then p.src i else old i

def skip : Patch := ⟨0, blank⟩

theorem untouched (p : Patch) (old : Mem) (h : p.count = 0) : p.apply old = old := by
  funext i
  exact ite_eq_right (by omega)

theorem Patch.live (p : Patch) (old : Mem) :
    value (p.apply old) p.count = value p.src p.count :=
  value_eq (fun _ hi => ite_eq_left hi)

theorem Patch.suffix (p : Patch) (old : Mem) :
    ∀ j, p.count ≤ j → p.apply old j = old j := fun j hj => ite_eq_right (by omega)

structure Reply where
  code : Nat
  dst : Patch
  scratch : Patch

def reject (code : Nat) : Reply := ⟨code,skip,skip⟩

def commit (c : Nat) (s : Mem) : Reply :=
  let n := trim s width
  if n ≤ c then ⟨n,⟨n,s⟩,⟨width,s⟩⟩ else ⟨tooSmall,skip,⟨width,s⟩⟩

def Input.valid (x : Input) := decide (x.len ≤ x.cap ∧ x.cap ≤ limit)

def inputs {count : Nat} (read : Fin count → Input) := List.ofFn read

/-- The count and capacity guards precede descriptor enumeration. Validating
    descriptors does not examine limb contents. Scratch is private after the
    guards. Its first width words start at zero and are overwritten by the fold. -/
def run (count c sc : Nat) (read : Fin count → Input) : Reply :=
  if count > limit ∨ c > width then reject badMeta
  else
    let xs := inputs read
    if xs.all Input.valid then
      if sc < width ∨ sc > 2 * width then reject badScratch
      else commit c (batch width blank xs)
    else reject badMeta

def Output (c v : Nat) (r : Reply) : Prop :=
  r.scratch.count = width ∧
  (if v < scale c then
    r.code = r.dst.count ∧ r.code ≤ c ∧
    (∀ k, r.code ≤ k ↔ v < scale k) ∧
    ∀ old, value (r.dst.apply old) r.code = v ∧
      ∀ i, r.code ≤ i → r.dst.apply old i = old i
   else r.code = tooSmall ∧ r.dst.count = 0)

theorem commit_correct (c : Nat) (s : Mem) : Output c (value s width) (commit c s) := by
  have hc := canonical s width
  unfold Output commit
  dsimp only
  split
  · next h =>
    rw [ite_eq_left ((hc.2.2 c).mp h)]
    refine ⟨rfl, rfl, h, hc.2.2, fun old => ?_⟩
    exact ⟨(Patch.live ⟨trim s width,s⟩ old).trans hc.2.1, Patch.suffix ⟨trim s width,s⟩ old⟩
  · next h =>
    rw [ite_eq_right (mt (hc.2.2 c).mpr h)]
    exact ⟨rfl,rfl,rfl⟩

def NoStores (code : Nat) (r : Reply) : Prop :=
  r.code = code ∧ r.dst.count = 0 ∧ r.scratch.count = 0

def Spec (count c sc : Nat) (read : Fin count → Input) (r : Reply) : Prop :=
  if count ≤ limit ∧ c ≤ width ∧ ∀ i, (read i).len ≤ (read i).cap ∧ (read i).cap ≤ limit then
    if width ≤ sc ∧ sc ≤ 2 * width then Output c (sum (inputs read)) r
    else NoStores badScratch r
  else NoStores badMeta r

theorem valid_iff {n : Nat} (read : Fin n → Input) :
    (inputs read).all Input.valid ↔ ∀ i, (read i).len ≤ (read i).cap ∧ (read i).cap ≤ limit := by
  rw [List.all_eq_true]
  constructor
  · intro h i
    exact of_decide_eq_true (h (read i) (List.mem_ofFn.mpr ⟨i,rfl⟩))
  · intro h x hx
    obtain ⟨i,rfl⟩ := List.mem_ofFn.mp hx
    exact decide_eq_true_iff.mpr (h i)

theorem eligible {count : Nat} {read : Fin count → Input} (hn : count ≤ limit)
    (hv : (inputs read).all Input.valid) :
    value (batch width blank (inputs read)) width = sum (inputs read) := by
  have h : ∀ x ∈ inputs read, x.len ≤ limit := by
    intro x hx
    have h1 := List.all_eq_true.mp hv x hx
    unfold Input.valid at h1
    have := of_decide_eq_true h1
    omega
  have h2 : (inputs read).length < base := by
    rw [inputs, List.length_ofFn]
    exact Nat.lt_of_le_of_lt hn (show limit < base by decide)
  have h3 : value blank width + sum (inputs read) < scale width := by
    rw [blank_value, Nat.zero_add]; exact sufficient h h2
  have hb := (batch_correct (w := width) (fun x hx => Nat.le_succ_of_le (h x hx)) h3).1
  rw [hb,blank_value,Nat.zero_add]

theorem run_correct (count c sc : Nat) (read : Fin count → Input) :
    Spec count c sc read (run count c sc read) := by
  unfold run
  dsimp only
  split
  · next hn =>
    rw [Spec, ite_eq_right (by intro h; omega)]
    exact ⟨rfl,rfl,rfl⟩
  · next hn =>
    split
    · next hv =>
      rw [Spec, ite_eq_left ⟨by omega,by omega,(valid_iff read).mp hv⟩]
      by_cases hs : sc < width ∨ sc > 2 * width
      · rw [ite_eq_right (by omega), ite_eq_left hs]
        exact ⟨rfl,rfl,rfl⟩
      · rw [ite_eq_left (by omega), ite_eq_right hs, ← eligible (read := read) (by omega) hv]
        exact commit_correct _ _
    · next hv =>
      rw [Spec, ite_eq_right (fun h => hv ((valid_iff read).mpr h.2.2))]
      exact ⟨rfl,rfl,rfl⟩

/-- Status codes are disjoint. On every error the output write set is empty. -/
theorem errors {count c sc : Nat} {read : Fin count → Input} {r : Reply}
    (h : Spec count c sc read r) (bad : width < r.code) :
    r.dst.count = 0 ∧ (∀ old, r.dst.apply old = old) ∧
    (r.code = badMeta ∨ r.code = badScratch ∨ r.code = tooSmall) := by
  suffices z : r.dst.count = 0 ∧ (r.code = badMeta ∨ r.code = badScratch ∨ r.code = tooSmall) from
    ⟨z.1, fun old => untouched _ old z.1, z.2⟩
  unfold Spec at h
  split at h
  · next hc =>
    split at h
    · have dst := h.2
      split at dst
      · have := dst.2.1
        omega
      · exact ⟨dst.2,Or.inr (Or.inr dst.1)⟩
    · exact ⟨h.2.1,Or.inr (Or.inl h.1)⟩
  · exact ⟨h.2.1,Or.inl h.1⟩

def pair (a b : Input) (i : Fin 2) := if i.val = 0 then a else b

theorem binary {a b : Input} {c sc : Nat} (ha : a.valid) (hb : b.valid)
    (hc : c ≤ width) (hsc : width ≤ sc ∧ sc ≤ 2 * width) :
    Output c (a.num + b.num) (run 2 c sc (pair a b)) := by
  have hp : inputs (pair a b) = [a,b] := rfl
  have hh := run_correct 2 c sc (pair a b)
  unfold Spec at hh
  have hn : 2 ≤ limit := by decide
  have hv : (inputs (pair a b)).all Input.valid := by simp [hp,ha,hb]
  rw [ite_eq_left ⟨hn,hc,(valid_iff _).mp hv⟩, ite_eq_left hsc, hp] at hh
  simpa [sum] using hh

/-- Apply the delayed commit to operand zero's entry memory, including any
    additional writable backing storage. The overflow case permits no store. -/
theorem binary_alias {a b : Input} {c sc : Nat} (ha : a.valid) (hb : b.valid)
    (hc : c ≤ width) (hsc : width ≤ sc ∧ sc ≤ 2 * width) :
    let r := run 2 c sc (pair a b)
    if a.num + b.num < scale c then
      value (r.dst.apply a.buf) r.code = a.num + b.num ∧
      ∀ i, r.code ≤ i → r.dst.apply a.buf i = a.buf i
    else r.code = tooSmall ∧ r.dst.count = 0 ∧ r.dst.apply a.buf = a.buf := by
  have h := (binary ha hb hc hsc).2
  dsimp only
  split
  · next ok =>
    rw [ite_eq_left ok] at h
    exact h.2.2.2 a.buf
  · next bad =>
    rw [ite_eq_right bad] at h
    exact ⟨h.1,h.2,untouched _ _ h.2⟩

end ExactSum

#print axioms ExactSum.trace
#print axioms ExactSum.address_trace
#print axioms ExactSum.progress
#print axioms ExactSum.no_wrap
#print axioms ExactSum.Result.parts
#print axioms ExactSum.Result.eq_worker
#print axioms ExactSum.compareWords_correct
#print axioms ExactSum.canonical
#print axioms ExactSum.batch_correct
#print axioms ExactSum.initial_batch
#print axioms ExactSum.run_correct
#print axioms ExactSum.errors
#print axioms ExactSum.binary_alias
