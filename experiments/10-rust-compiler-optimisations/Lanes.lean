-- The four partial sums and the modulo-2^64 fold in the model.
structure Sums where
  a : UInt64
  b : UInt64
  c : UInt64
  d : UInt64

def combine (s : Sums) := (s.a + s.c) + (s.b + s.d)

def step (s t : Sums) : Sums :=
  ⟨s.a + t.a, s.b + t.b, s.c + t.c, s.d + t.d⟩

def flatten : List Sums → List UInt64
  | [] => []
  | t :: ts => t.a :: t.b :: t.c :: t.d :: flatten ts

theorem left_comm (a b c : UInt64) : a + (b + c) = b + (a + c) := by
  rw [← UInt64.add_assoc, UInt64.add_comm a b, UInt64.add_assoc]

theorem lanes_fold (ts : List Sums) (tail : List UInt64) (s : Sums) :
    tail.foldl (· + ·) (combine (ts.foldl step s)) =
    (flatten ts ++ tail).foldl (· + ·) (combine s) := by
  induction ts generalizing s with
  | nil => rfl
  | cons t ts ih =>
    have h : combine (step s t) = combine s + t.a + t.b + t.c + t.d := by
      simp only [combine, step, left_comm, UInt64.add_comm]
    simp only [List.foldl_cons, ih, h, flatten, List.cons_append]
#print axioms lanes_fold
