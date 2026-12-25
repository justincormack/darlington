
-- A batch expands to k dequeue attempts, preserving their individual
-- replies, including failures once empty. One command may enqueue too.
inductive Group where
  | one (r : Request)
  | drain (k : Nat)
def expand (ops : List Group) : List Request := ops.flatMap fun
  | .one r => [r]
  | .drain k => List.replicate k none
def BatchGoal (f : Nat → List Group → Result) : Prop :=
  ∀ c ops, Valid c [] (expand ops) (f c ops)
