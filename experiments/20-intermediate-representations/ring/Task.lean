import Std

-- some x enqueues unless full. none dequeues and emits the optional head.
-- Capacity zero is legal. Only dequeue results are observable.
def fifo (cap : Nat) (q : List Nat) : List (Option Nat) → List (Option Nat)
  | [] => []
  | some x :: ops => fifo cap (if q.length < cap then q ++ [x] else q) ops
  | none :: ops => q.head? :: fifo cap q.tail ops

def slot (cap h i : Nat) :=
  if h+i < cap then h+i else h+i-cap

def advance (cap h : Nat) := if h+1 = cap then 0 else h+1

def drive (a : Array Nat) (h len : Nat) : List (Option Nat) → List (Option Nat)
  | [] => []
  | some x :: ops =>
    if len < a.size then
      drive (a.setIfInBounds (slot a.size h len) x) h (len+1) ops
    else drive a h len ops
  | none :: ops =>
    if len = 0 then none :: drive a h len ops
    else a[h]? :: drive a (advance a.size h) (len-1) ops

def target (cap : Nat) (ops : List (Option Nat)) :=
  drive (Array.replicate cap 0) 0 0 ops

def Goal : Prop := ∀ cap ops, target cap ops = fifo cap [] ops
