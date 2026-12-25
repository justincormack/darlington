import Engine

def ValidOp (op : Op) : Prop := ∀ b s x, op b s x = post b s x
theorem post_ok : ValidOp post := fun _ _ _ => rfl
theorem pre_ok : ValidOp pre := by intro b s x; cases b <;> simp [pre,post]
theorem scale_ok : ValidOp scale := by intro b s x; cases b <;> simp [scale,post]
theorem mask_ok : ValidOp mask := by
  intro b s x
  have ones : s &&& 0xffffffffffffffff = s := by bv_decide
  cases b <;> simp [mask,post,ones]

theorem more (a : Action) (c : Cursor) (n : Nat) : walk a c (n+1) = walk a (a c) n := by
  cases c; rfl
theorem plus (a : Action) (c : Cursor) (n m : Nat) :
    walk a (walk a c n) m = walk a c (n+m) := by
  induction n generalizing c with
  | zero => cases c; simp [walk,loop25]
  | succ n ih => rw [more, ih, Nat.succ_add,more]
def Width (g : Action → Action) (k : Nat) := ∀ a c, g a c = walk a c k
theorem single : Width (fun a => a) 1 := by intro a c; rw [more]; simp [walk,loop25]
theorem extend {g k} (w : Width g k) : Width (fun a => twiceWith (g a) a) (k+1) := by
  intro a c
  change a (g a c) = _
  rw [w,← plus]
  exact single a _
theorem blocks {g k} (w : Width g k) (a c n) :
    walk (g a) c n = walk a c (k*n) := by
  induction n generalizing c with
  | zero => cases c; simp [walk,loop25]
  | succ n ih => rw [more, ih,w,plus,Nat.mul_succ,Nat.add_comm]

theorem readStep {α : Type} [Inhabited α] (xs : Array α) (i : USize)
    (hn : (USize.ofNat xs.size).toNat = xs.size) (h : i.toNat < xs.size) :
    xs.toList.drop i.toNat = loadAt xs i :: xs.toList.drop (i.toNat+1) := by
  have hi : i < USize.ofNat xs.size := USize.lt_iff_toNat_lt.mpr (hn.symm ▸ h : i.toNat < _)
  rw [List.drop_eq_getElem_cons (by simpa using h : i.toNat < xs.toList.length), loadAt, dite_eq_left hi]
  rfl

-- The unprocessed suffix still contains exactly the original words in reuse mode.
theorem overwrite (xs out : Words) (i : USize) (done : List UInt64)
    (hn : (USize.ofNat xs.size).toNat = xs.size) (hi : i.toNat < xs.size)
    (len : done.length = i.toNat)
    (buf : out.toList = done ++ xs.toList.drop i.toNat) (y : UInt64) :
    loadAt out i = loadAt xs i ∧
    (replaceAt out i y).toList = (done ++ [y]) ++ xs.toList.drop (i.toNat+1) := by
  have sz := congrArg List.length buf
  simp [len] at sz
  have eq : out.size = xs.size := by omega
  have big : i < USize.ofNat out.size := by rw [USize.lt_iff_toNat_lt, eq, hn]; exact hi
  constructor
  · have r := readStep out i (by rw [eq,hn]) (by omega)
    rw [buf, ← len, List.drop_left, len,readStep xs i hn hi] at r
    exact (List.cons.inj r).1.symm
  · rw [replaceAt,dite_eq_left big,Array.uset,Array.toList_set,buf, List.set_append_right _ _ (by omega),
        readStep xs i hn hi]
    simp [len]

theorem finishScan (xs : Words) (fs : Flags) (op : Op) (v : ValidOp op)
    (reuse : Bool) (hn : (USize.ofNat xs.size).toNat = xs.size) (eq : xs.size = fs.size)
    (c : Cursor) (done : List UInt64) (n : Nat)
    (endAt : c.pos.toNat+n = xs.size) (len : done.length = c.pos.toNat)
    (buf : c.buf.toList = done ++ if reuse then xs.toList.drop c.pos.toNat else []) :
    (walk (tick op reuse (if reuse then #[] else xs) fs) c n).buf.toList =
      done ++ scanList c.acc (xs.toList.drop c.pos.toNat) (fs.toList.drop c.pos.toNat) := by
  induction n generalizing c done with
  | zero =>
    have z : xs.toList.drop c.pos.toNat = [] := List.drop_eq_nil_of_le (by simp; omega)
    simp [walk,loop25,buf,z,scanList]
  | succ n ih =>
    have hi : c.pos.toNat < xs.size := by omega
    have inc : (c.pos+1).toNat = c.pos.toNat+1 := by
      have lim := (USize.ofNat xs.size).toNat_lt_size
      rw [hn] at lim
      rw [USize.toNat_add,USize.toNat_one,Nat.mod_eq_of_lt (show c.pos.toNat+1 < USize.size by omega)]
    let y := post (loadAt fs c.pos) c.acc (loadAt xs c.pos)
    let d := tick op reuse (if reuse then #[] else xs) fs c
    have pos : d.pos.toNat = c.pos.toNat+1 := inc
    have step : d.acc = y ∧ d.buf.toList = (done ++ [y]) ++
          if reuse then xs.toList.drop d.pos.toNat else [] := by
      cases reuse
      · simp [d,tick,v _ _ _,y,show c.buf.toList = done by simpa using buf]
      · have hw := overwrite xs c.buf c.pos done hn hi len (by simpa using buf) y
        simp only [d,tick,ite_true,hw.1,v _ _ _,inc]
        exact ⟨rfl,hw.2⟩
    rw [more,ih d (done++[y]) (by omega) (by simp [len,pos]) step.2,step.1,pos,
      readStep xs c.pos hn hi,readStep fs c.pos (by rw [← eq,hn]) (by omega)]
    simp [scanList,y,post]

theorem verified {k group op} (w : Width group k) (v : ValidOp op) (reuse cap) :
    Goal (grouped k group op reuse cap) := by
  intro xs fs eq
  unfold grouped
  split
  next hn =>
    dsimp only
    rw [blocks w,plus,Nat.div_add_mod]
    simpa using finishScan xs fs op v reuse hn eq
      ⟨0,0,if reuse then xs else Array.emptyWithCapacity (cap xs.size)⟩ [] xs.size
      (by simp) (by simp) (by cases reuse <;> simp)
  next => exact starter_ok xs fs eq

theorem correct (op : Op) (v : ValidOp op) (skip : Bool) (fs : Flags) (n : USize) (xs : Words) (i : USize) (s : UInt64)
    (h : n.toNat = xs.size) (g : xs.size = fs.size) :
    (go op skip fs n xs i s h g).toList = xs.toList.take i.toNat ++ scanList s (xs.toList.drop i.toNat) (fs.toList.drop i.toNat) := by
  rw [go]
  split
  next ha =>
    have q := USize.lt_iff_toNat_lt.mp ha
    have a : i.toNat < xs.toList.length := by simp; omega
    have b : i.toNat < fs.toList.length := by simp; omega
    rw [correct op v, nextIdx ha]
    unfold Array.uset Array.uget
    simp only [v _ _ _, post]
    cases skip
    · simp only [Bool.false_and, Bool.false_eq_true, ite_false]
      rw [Array.toList_set, List.drop_set_of_lt (by omega),
      List.take_succ_eq_append_getElem (by simpa using a),
      List.take_set_of_le (by omega), List.getElem_set_self,
      List.drop_eq_getElem_cons a, List.drop_eq_getElem_cons b]
      simp [scanList]
    · simp only [Bool.true_and]
      by_cases flag : fs[i.toNat]'(by omega) = true
      · simp only [ite_eq_left flag]
        rw [List.take_succ_eq_append_getElem a, List.drop_eq_getElem_cons a, List.drop_eq_getElem_cons b]
        simp [scanList, flag]
      simp only [ite_eq_right flag]
      rw [Array.toList_set, List.drop_set_of_lt (by omega),
        List.take_succ_eq_append_getElem (by simpa using a),
        List.take_set_of_le (by omega), List.getElem_set_self,
        List.drop_eq_getElem_cons a, List.drop_eq_getElem_cons b]
      simp [scanList, flag]
  next ha =>
    rw [USize.lt_iff_toNat_lt] at ha
    have a : xs.toList.length ≤ i.toNat := by simp; omega
    simp [List.take_of_length_le a, List.drop_eq_nil_of_le a, scanList]
termination_by n.toNat - i.toNat
decreasing_by rw [nextIdx (show i < n by assumption)]; omega

theorem direct_ok {op} (v : ValidOp op) (skip) : Goal (direct op skip) := by
  intro xs fs g
  unfold direct
  split
  next h => simpa using correct op v skip fs (USize.ofNat xs.size) xs 0 0 (USize.toNat_ofNat_of_lt' h) g
  next => exact starter_ok xs fs g
