import Start

abbrev Op := Bool → UInt64 → UInt64 → UInt64
@[inline] def post : Op := fun b s x => if b then x else s+x
@[inline] def pre : Op := fun b s x => (if b then 0 else s)+x
@[inline] def mask : Op := fun b s x => (s &&& (if b then 0 else 0xffffffffffffffff))+x
@[inline] def scale : Op := fun b s x => s * (if b then 0 else 1) + x

structure Cursor where
  pos : USize
  acc : UInt64
  buf : Words

theorem bound {i : USize} {n : Nat} (h : i < USize.ofNat n) : i.toNat < n :=
  Nat.lt_of_lt_of_le (USize.lt_iff_toNat_lt.mp h) (Nat.mod_le _ USize.size)
@[inline] def loadAt {α : Type} [Inhabited α] (xs : Array α) (i : USize) :=
  if h : i < USize.ofNat xs.size then xs.uget i (bound h) else default
@[inline] def replaceAt (xs : Words) (i : USize) (x : UInt64) :=
  if h : i < USize.ofNat xs.size then xs.uset i x (bound h) else xs

abbrev Action := Cursor → Cursor
@[inline] def tick (op : Op) (reuse : Bool) (xs : Words) (fs : Flags) : Action := fun c =>
  let x := if reuse then loadAt c.buf c.pos else loadAt xs c.pos
  let y := op (loadAt fs c.pos) c.acc x
  ⟨c.pos+1, y, if reuse then replaceAt c.buf c.pos y else c.buf.push y⟩

@[inline] def twiceWith (a b : Action) : Action := fun c => b (a c)
@[specialize] def loop25 (a : Action) (i : USize) (s : UInt64) (out : Words) : Nat → Cursor
  | 0 => ⟨i,s,out⟩
  | n+1 =>
    let c := a ⟨i,s,out⟩
    loop25 a c.pos c.acc c.buf n
@[inline] def walk (a : Action) (c : Cursor) (n : Nat) := loop25 a c.pos c.acc c.buf n

@[inline] def grouped (k : Nat) (group : Action → Action) (op : Op)
    (reuse : Bool) (capacity : Nat → Nat) : Kernel := fun xs fs h =>
  if (USize.ofNat xs.size).toNat = xs.size then
    let n := xs.size
    let c : Cursor := ⟨0,0,if reuse then xs else Array.emptyWithCapacity (capacity n)⟩
    let step := tick op reuse (if reuse then #[] else xs) fs
    let mid := walk (group step) c (n/k)
    (walk step mid (n%k)).buf
  else starter xs fs h

-- Adapted from the calibration agent.
theorem nextIdx {i n : USize} (h : i < n) : (i+1).toNat = i.toNat+1 := by
  rw [USize.toNat_add, USize.toNat_one, Nat.mod_eq_of_lt]
  exact Nat.lt_of_le_of_lt (USize.lt_iff_toNat_lt.mp h) n.toNat_lt_size

-- Before i, xs contains the finished prefix. From i onward it is untouched.
@[specialize] def go (op : Op) (skip : Bool) (fs : @& Flags) (n : USize) (xs : Words) (i : USize) (s : UInt64)
    (h : n.toNat = xs.size) (g : xs.size = fs.size) : Words :=
  if a : i < n then
    have b := USize.lt_iff_toNat_lt.mp a
    let x := xs.uget i (by omega)
    let y := op (fs.uget i (by omega)) s x
    -- At a reset, x is already the output, so keep its existing box.
    go op skip fs n (if skip && fs.uget i (by omega) then xs else xs.uset i y (by omega))
      (i+1) y (by split <;> simp [Array.uset,h]) (by split <;> simp [Array.uset,g])
  else xs
termination_by n.toNat - i.toNat
decreasing_by rw [nextIdx a]; omega

@[inline] def direct (op : Op) (skip : Bool) : Kernel := fun xs fs g =>
  if h : xs.size < USize.size then
    go op skip fs (USize.ofNat xs.size) xs 0 0 (USize.toNat_ofNat_of_lt' h) g
  -- The specification also covers sizes beyond the machine index range.
  else starter xs fs g
