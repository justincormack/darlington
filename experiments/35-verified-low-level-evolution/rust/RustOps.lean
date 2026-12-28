import Model

namespace Rust35
open Pilot
instance : NeZero radix := ⟨by decide⟩

def overflow (x y : Word) : Word × Bool :=
  (x + y, decide (x.val + y.val ≥ radix))
def cast64 (b : Bool) : Word := if b then 1 else 0
def or64 (x y : Word) : Word := ⟨x.val ||| y.val, Nat.or_lt_two_pow x.isLt y.isLt⟩
def gt64 (x y : Word) : Bool := decide (x.val > y.val)
def ne64 (x y : Word) : Bool := decide (x.val ≠ y.val)
def quad (a b c d : Word) : Quad := fun i =>
  match i.val with
  | 0 => a
  | 1 => b
  | 2 => c
  | _ => d

abbrev Writes := List (Fin 4 × Word)
def applyWrites (out : Quad) (ws : Writes) : Quad :=
  ws.foldl (fun t p i => if i = p.1 then p.2 else t i) out

def result (f : Frame) (r : Word × Writes) : Nat × Frame :=
  (r.1.val, {f with out := applyWrites f.out r.2})

end Rust35
