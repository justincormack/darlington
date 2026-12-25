import Spec

def go (c : Nat) (q : List Nat) : List Request → Result
  | [] => ([], q)
  | some x :: ops =>
    if q.length < c then emit (true, none) (go c (q ++ [x]) ops)
    else emit (false, none) (go c q ops)
  | none :: ops => emit (!q.isEmpty, q.head?) (go c q.tail ops)

def target : QueueFn := fun c ops => go c [] ops
