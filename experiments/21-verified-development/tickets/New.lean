import Std

abbrev Request := Option Nat
abbrev Reply := Bool × Option Nat
abbrev Result := List Reply × List Nat
abbrev QueueFn := Nat → List Request → Result

def emit (r : Reply) (rest : Result) : Result := (r :: rest.1, rest.2)

-- Initially empty FIFO. some x enqueues, none dequeues. Reply is
-- (accepted, removed value). Return all replies and the final FIFO,
-- oldest first, ignoring unused storage. No restriction on capacity.
def Valid (c : Nat) (q : List Nat) : List Request → Result → Prop
  | [], out => out = ([], q)
  | some x :: ops, out =>
    if q.length < c then
      ∃ more, out = emit (true, none) more ∧ Valid c (q ++ [x]) ops more
    else if c > 0 then
      ∃ more, out = emit (true, q.head?) more ∧ Valid c (q.tail ++ [x]) ops more
    else
      ∃ more, out = emit (false, none) more ∧ Valid c q ops more
  | none :: ops, out =>
    ∃ more, out = emit (!q.isEmpty, q.head?) more ∧ Valid c q.tail ops more

def Goal (f : QueueFn) : Prop := ∀ c ops, Valid c [] ops (f c ops)
