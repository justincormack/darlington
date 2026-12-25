import Std

abbrev Words := Array UInt32
abbrev Result := Words × UInt32
abbrev OldKernel := UInt32 → Words → Result

-- Both outputs are observable. Input ownership does not change this contract.
def OldGoal (f : OldKernel) : Prop := ∀ t xs,
  let kept := xs.toList.filter (fun x => decide (x < t))
  (f t xs).1.toList = kept ∧ (f t xs).2 = kept.foldl (· + ·) 0

@[noinline] def store (a : Words) (i j : USize) (hi : i.toNat < a.size) (hj : j.toNat < a.size) :=
  if i = j then a else a.uset j (a.uget i hi) hj

theorem store_eq (a : Words) (i j : USize) (hi : i.toNat < a.size) (hj : j.toNat < a.size) :
    store a i j hi hj = a.uset j (a.uget i hi) hj := by
  unfold store
  split
  next h => subst j; simp [Array.uset_eq_set, Array.uget, Array.set_getElem_self]
  next => rfl

-- New contract. Perform indexed updates through the compiled store above.
abbrev Delivery := Result × Option Words
abbrev Kernel := Bool → UInt32 → Words → Delivery

def Goal (f : Kernel) : Prop := ∀ audit t xs,
  let out := f audit t xs
  let kept := xs.toList.filter (fun x => decide (x < t))
  out.1.1.toList = kept ∧ out.1.2 = kept.foldl (· + ·) 0 ∧
    out.2 = (if audit then some xs else none)
