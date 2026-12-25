import Std
abbrev Words := Array UInt32
abbrev Result := Words × Words
abbrev Kernel := UInt32 → Words → Result

def Goal (f : Kernel) : Prop := ∀ t xs,
  (f t xs).1.toList = xs.toList.filter (fun x => decide (x < t)) ∧
  (f t xs).2.toList = xs.toList.filter (fun x => decide (t ≤ x))
