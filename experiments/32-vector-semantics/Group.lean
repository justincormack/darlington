-- Mathematical target for one group. Read offsets are relative to input word i.
namespace Group32
abbrev W := Fin 64 → Bool
def pc (x : W) := (List.ofFn x).count true
def contribution (pair : Bool) (x : Nat → W) (j : Nat) :=
  if pair then pc (fun bit => xor (x j bit) (x (j+1) bit)) else pc (x j)
def prefixSum (pair : Bool) (x : Nat → W) (i : Nat) :=
  ((List.range i).map (contribution pair x)).sum

structure Step where
  next : Nat
  more : Bool
  reads : List Nat
  writes : List Nat
  acc : List Nat
  carry : Option W

def Legal (i k m : Nat) := 0 < k ∧ i+k ≤ m
def Counts (pair : Bool) (x : Nat → W) (i k m : Nat) (incoming : List Nat)
    (out : Step) : Prop :=
  Legal i k m ∧ incoming.sum % 2^64 = prefixSum pair x i % 2^64 ∧
  out.next = i+k ∧ (out.more = true ↔ i+k+k ≤ m) ∧
  (∀ j ∈ out.reads, j < k + pair.toNat) ∧ out.writes = [] ∧
  out.acc.sum % 2^64 = prefixSum pair x (i+k) % 2^64 ∧
  (∀ w ∈ out.carry, w = x (i+k))

def kept (xs : List Nat) := xs.filter (fun x => x % 2 == 1)
def Compact (strict : Bool) (xs : List Nat) (i k : Nat) (out : Step)
    (committed : List Nat) : Prop :=
  Legal i k xs.length ∧ out.next = i+k ∧ (out.more = true ↔ i+k+k ≤ xs.length) ∧
  committed = kept (xs.take (i+k)) ∧
  out.acc.sum % 2^64 = committed.sum % 2^64 ∧ (∀ j ∈ out.reads, j < k) ∧
  (∀ j ∈ out.writes, (kept (xs.take i)).length ≤ j ∧
    j < (if strict then committed.length else xs.length))
end Group32
