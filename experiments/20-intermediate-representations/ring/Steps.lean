import Task

-- Functional memory. Stale entries outside the live queue may be arbitrary.
def store (cap : Nat) (m : Nat → Option Nat) (i x : Nat) : Nat → Option Nat :=
  fun j => if i = j then (if i < cap then some x else none) else m j

def model (cap : Nat) (m : Nat → Option Nat) (h len : Nat) :
    List (Option Nat) → List (Option Nat)
  | [] => []
  | some x :: ops =>
    if len < cap then
      model cap (store cap m (slot cap h len) x) h (len+1) ops
    else model cap m h len ops
  | none :: ops =>
    if len = 0 then none :: model cap m h len ops
    else m h :: model cap m (advance cap h) (len-1) ops
