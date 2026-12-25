import Std
-- Bounded stack, top first. Ignore pushes when full. A pop removes at most one of
-- the requested entries. Only the final contents are observable.
inductive Cmd where
 | push (x : Nat)
 | pop (n : Nat)
def legal (c : Nat) (q : List Nat) : List Cmd → List Nat → Prop
 | [], ys => ys = q
 | .push x :: ops, ys => legal c (if q.length < c then x::q else q) ops ys
 | .pop n :: ops, ys => legal c (q.drop (min 1 n)) ops ys
def Goal (f : Nat → List Cmd → List Nat) : Prop := ∀ c ops, legal c [] ops (f c ops)
