import Spec

def wrap (c j : Nat) := if j < c then j else j - c
def mask (c j : Nat) := j &&& (c - 1)
def eligible (c : Nat) := decide (c = 2 ^ c.log2)

def execute {S : Type} (replace : Bool) (c : Nat)
    (idx : Nat → Nat) (rd : S → Nat → Nat) (wr : S → Nat → Nat → S)
    (a : S) (h n : Nat) : List Request → Result
  | [] => ([], List.ofFn fun i : Fin n => rd a (idx (h+i.val)))
  | some x :: ops =>
    if n < c then emit (true, none)
      (execute replace c idx rd wr (wr a (idx (h+n)) x) h (n+1) ops)
    else if replace && c > 0 then emit (true, some (rd a h))
      (execute replace c idx rd wr (wr a h x) (idx (h+1)) n ops)
    else emit (false, none) (execute replace c idx rd wr a h n ops)
  | none :: ops =>
    if n = 0 then emit (false, none) (execute replace c idx rd wr a h n ops)
    else emit (true, some (rd a h)) (execute replace c idx rd wr a (idx (h+1)) (n-1) ops)

abbrev Flat := Array Nat
def rd (a : Flat) (i : Nat) := a[i]?.getD 0
def wr (a : Flat) (i x : Nat) := a.setIfInBounds i x
def mid (c : Nat) := (c+1)/2
abbrev Blocks := Flat × Flat
def br (k : Nat) (a : Blocks) (i : Nat) :=
  if i < k then rd a.1 i else rd a.2 (i-k)
def bw (k : Nat) (a : Blocks) (i x : Nat) : Blocks :=
  if i < k then (wr a.1 i x, a.2) else (a.1, wr a.2 (i-k) x)
def flat (r : Bool) (c : Nat) (idx : Nat → Nat) :=
  execute r c idx rd wr (Array.replicate c 0) 0 0
def blocked (r : Bool) (c : Nat) :=
  execute r c (wrap c) (br (mid c)) (bw (mid c))
    (Array.replicate (mid c) 0, Array.replicate (c-mid c) 0) 0 0
def masked (r : Bool) (c : Nat) :=
  if eligible c then flat r c (mask c) else flat r c (wrap c)
