import Std

abbrev Words := Array UInt32
abbrev Result := Words × UInt32
abbrev Kernel := UInt32 → Words → Result

-- Both outputs are observable. Input ownership does not change this contract.
def Goal (f : Kernel) : Prop := ∀ t xs,
  let kept := xs.toList.filter (fun x => decide (x < t))
  (f t xs).1.toList = kept ∧ (f t xs).2 = kept.foldl (· + ·) 0
