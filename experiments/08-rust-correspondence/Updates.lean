import Decode
import Grid

open Sparse Grid Wire

namespace Interval

abbrev Marks := Nat → Bool
def blank : Marks := fun _ => false
def mark (m : Marks) (i : Nat) : Marks := fun j => decide (j = i) || m j

theorem markedAgain (m : Marks) (i : Nat) (h : m i = true) : mark m i = m := by
  funext j
  by_cases e : j = i <;> simp [mark,e,h]

-- Logical sequence of writes. A mark is private to one interval.
def firsts (m : Marks) : List Nat → List Nat
  | [] => []
  | i::is => if m i then firsts m is else i :: firsts (mark m i) is

theorem member (m : Marks) (is : List Nat) (j : Nat) :
    j ∈ firsts m is ↔ j ∈ is ∧ m j = false := by
  induction is generalizing m with
  | nil => simp [firsts]
  | cons i is ih =>
    by_cases eq : j = i
    · subst j
      cases h : m i <;> simp [firsts,h,ih]
    · cases h : m i <;> simp [firsts,h,ih,mark,eq]

theorem distinct (m : Marks) (is : List Nat) : (firsts m is).Nodup := by
  induction is generalizing m with
  | nil => simp [firsts]
  | cons i is ih =>
    cases h : m i <;> simp [firsts,h,member,mark,ih]

theorem bounded (n : Nat) (is : List Nat) (ok : ∀ i ∈ is, i < n) :
    Valid n (firsts blank is) :=
  ⟨distinct _ _,fun i hi => ok i ((member _ _ _).mp hi).1⟩

-- Each change emits a cell write, even if that cell has saturated.
structure Run where
  marks : Marks
  cells : Values
  writes : List Nat

def walk (m : Marks) (out : Values) : List Nat → Run
  | [] => ⟨m,out,[]⟩
  | i::is =>
    if m i then walk m out is
    else
      let rest := walk (mark m i) (change out i) is
      { rest with writes := i :: rest.writes }

theorem walkSpec (m : Marks) (out : Values) (is : List Nat) :
    walk m out is = ⟨is.foldl mark m, (firsts m is).foldl change out, firsts m is⟩ := by
  induction is generalizing m out with
  | nil => rfl
  | cons i is ih =>
    cases h : m i
    · simp [walk,firsts,h,ih]
    · have same := markedAgain m i h
      simp [walk,firsts,h,ih,same]

theorem marked (m : Marks) (is : List Nat) (i : Nat) :
    is.foldl mark m i = true ↔ i ∈ is ∨ m i = true := by
  induction is generalizing m with
  | nil => simp
  | cons j is ih => simp [ih,mark,or_assoc,or_left_comm]

theorem prefixMarks (xs : Values) (pre : List Nat) (i : Nat) :
    (walk blank xs pre).marks i = true ↔ i ∈ pre := by
  simp [walkSpec,marked,blank]

theorem splitWrites (m : Marks) (a b : List Nat) :
    firsts m (a ++ b) = firsts m a ++ firsts (a.foldl mark m) b := by
  induction a generalizing m with
  | nil => simp [firsts]
  | cons i is ih =>
    cases h : m i
    · simp [firsts,h,ih]
    · have same := markedAgain m i h
      simp [firsts,h,ih,same]

-- A snapshot write has the same payload at every visit to a position.
theorem snapshotSize (xs out : Values) (is : List Nat) :
    (is.foldl (copyChange xs) out).size = out.size := by
  induction is generalizing out with
  | nil => rfl
  | cons i is ih => rw [List.foldl_cons, ih, copyChange, Array.size_set!]

theorem snapshotAt (xs out : Values) (is : List Nat) (j : Nat)
    (hj : j < out.size) (ok : ∀ i ∈ is, i < out.size) :
    (is.foldl (copyChange xs) out)[j]! = if j ∈ is then inc xs[j]! else out[j]! := by
  induction is generalizing out with
  | nil => simp
  | cons i is ih =>
    have rest : ∀ k ∈ is, k < (copyChange xs out i).size := by
      simp only [copyChange,Array.size_set!]
      exact fun k hk => ok k (List.mem_cons_of_mem i hk)
    rw [List.foldl_cons, ih _ (by simpa [copyChange] using hj) rest]
    by_cases eq : j = i
    · subst j
      rw [copyChange,Array.getElem!_set!_self _ _ _ hj]; simp
    · rw [copyChange,Array.getElem!_set!_ne _ _ _ _ (Ne.symm eq)]; simp [eq]

theorem eraseLater (xs : Values) (is : List Nat) (ok : ∀ i ∈ is, i < xs.size) :
    (firsts blank is).foldl (copyChange xs) xs = is.foldl (copyChange xs) xs := by
  apply Array.ext (by simp [snapshotSize])
  intro j h₁ h₂
  have hj : j < xs.size := by simpa [snapshotSize] using h₂
  rw [← getElem!_pos ((firsts blank is).foldl (copyChange xs) xs) j h₁, ← getElem!_pos (is.foldl (copyChange xs) xs) j h₂,
      snapshotAt _ _ _ _ hj (bounded _ _ ok).2, snapshotAt _ _ _ _ hj ok]
  simp [member,blank]

theorem accepted (xs : Values) (is : List Nat) (ok : ∀ i ∈ is, i < xs.size) :
    (walk blank xs is).cells = is.foldl (copyChange xs) xs := by
  rw [walkSpec]
  exact (Grid.remaining xs xs _ (bounded _ _ ok) (by simp)).trans (eraseLater xs is ok)

abbrev Observation := Bool × Values

def reference (xs : Values) (is : List Nat) : Observation :=
  if ∀ i ∈ is, i < xs.size then (true,is.foldl (copyChange xs) xs) else (false,xs)

-- Validation inspects only size and IDs. The walk is confined to the true branch.
def checked (xs : Values) (is : List Nat) : Observation × List Nat :=
  if is.all (· < xs.size) then
    let r := walk blank xs is
    ((true,r.cells),r.writes)
  else ((false,xs),[])

theorem atomic (xs : Values) (is : List Nat) (j : Nat)
    (bad : j ∈ is) (outside : xs.size ≤ j) :
    checked xs is = ((false,xs),[]) := by
  have invalid : ¬ ∀ i ∈ is, i < xs.size := fun ok => Nat.not_lt.mpr outside (ok j bad)
  simp [checked,List.all_eq_true,invalid]

theorem correct (xs : Values) (is : List Nat) :
    (checked xs is).1 = reference xs is := by
  by_cases ok : ∀ i ∈ is, i < xs.size
  · have all : is.all (· < xs.size) := List.all_eq_true.mpr fun i hi => decide_eq_true (ok i hi)
    rw [reference,ite_eq_left ok,checked,ite_eq_left all]; simp [accepted xs is ok]
  · simp [reference,checked,List.all_eq_true,ok]

theorem writesOnce (xs : Values) (is : List Nat) (ok : ∀ i ∈ is, i < xs.size) :
    (checked xs is).2 = firsts blank is := by
  have all : is.all (· < xs.size) := List.all_eq_true.mpr fun i hi => decide_eq_true (ok i hi)
  rw [checked,ite_eq_left all,walkSpec]

-- Stride expansion is the same on the two sides. The new work concerns
-- external IDs. The service adapter fixes eight rows and supplies the width.
def logical (width : Nat) : Batch → Reports
  | .external rs => rs
  | .scheduled ss => ss.map fun s =>
    if s == 0 then [] else schedule width width s.toNat 0 8

abbrev Step := Values → List Nat → Observation

def history (step : Step) (xs : Values) : Reports → List Observation
  | [] => []
  | is::rest =>
    let result := step xs is
    result :: history step result.2 rest

def run (group : List Fragment → Option Reports) (step : Step)
    (width : Nat) (xs : Values) (ps : List Packet) : Option (Batch × List Observation) :=
  (decode group ps).map fun batch => (batch,history step xs (logical width batch))

def once : Step := fun xs is => (checked xs is).1

theorem batchCorrect (width : Nat) (xs : Values) (ps : List Packet) :
    run borrow once width xs ps = run materialise reference width xs ps := by
  have eq : once = reference := funext fun a => funext (correct a)
  unfold run
  rw [sameReports,eq]

theorem noIntervals (width : Nat) (xs : Values) (ps : List Packet)
    (bad : decode contract ps = none) :
    run borrow once width xs ps = none := by
  rw [run,borrowedCorrect,bad]
  rfl

theorem sixSteps (width : Nat) (xs : Values) (ps : List Packet) (rs : Reports)
    (ok : decode contract ps = some (.external rs)) :
    ∃ steps, run borrow once width xs ps = some (.external rs,steps) ∧
      steps.length = 6 ∧ steps = history reference xs rs := by
  have len (a : Values) (ids : Reports) : (history reference a ids).length = ids.length := by
    induction ids generalizing a with
    | nil => rfl
    | cons _ _ ih => simp [history,ih]
  rw [batchCorrect,run,materialCorrect,ok]
  exact ⟨_,rfl,(len xs rs).trans (six ps rs ok),rfl⟩

-- Rejecting the last ID after a duplicate, continuing with a new interval.
example : history once #[0] [[0,0,1],[0]] = [(false,#[0]),(true,#[1])] := by decide

-- Stopping validation at the first duplicate misses the invalid suffix.
example : (reference #[0] [0,0]).1 ≠ (reference #[0] [0,0,1]).1 := by decide

-- Naive current-value writes can increment twice.
example : [0,0].foldl change #[0] ≠ (reference #[0] [0,0]).2 := by decide

-- Saturation does not imply the absence of a write.
example : checked #[0xffffffffffffffff] [0,0] =
    ((true,#[0xffffffffffffffff]),[0]) := by decide

#print axioms prefixMarks
#print axioms splitWrites
#print axioms bounded
#print axioms eraseLater
#print axioms writesOnce
#print axioms atomic
#print axioms correct
#print axioms batchCorrect
#print axioms noIntervals
#print axioms sixSteps
end Interval
