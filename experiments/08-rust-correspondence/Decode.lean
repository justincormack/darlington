import Init

namespace Wire

abbrev Packet := List UInt8
abbrev Tag := Fin 6
abbrev Word := UInt8 × UInt8 × UInt8 × UInt8
abbrev Body := List Word
abbrev Fragment := Tag × Body

def value : Word → Nat
  | (a,b,c,d) => a.toNat + 256*b.toNat + 65536*c.toNat + 16777216*d.toNat

-- Nested base-256 evaluation with a fixed-width result.
def readLE : Word → UInt32
  | (a,b,c,d) => (a.toNat + 256*(b.toNat + 256*(c.toNat + 256*d.toNat))).toUInt32

theorem fits (w : Word) : value w < 2^32 := by
  obtain ⟨a,b,c,d⟩ := w
  have := a.toNat_lt
  have := b.toNat_lt
  have := c.toNat_lt
  have := d.toNat_lt
  simp only [value]
  omega

theorem exactWord (w : Word) :
    (readLE w).toNat = value w ∧ (readLE w).toUInt64.toNat = value w := by
  have bound := fits w
  obtain ⟨a,b,c,d⟩ := w
  simp [readLE, value] at *
  omega

def bytes : Body → Packet
  | [] => []
  | (a,b,c,d) :: ws => a :: b :: c :: d :: bytes ws

def chunks : Packet → Option Body
  | [] => some []
  | a::b::c::d::rest => ((a,b,c,d) :: ·) <$> chunks rest
  | [_] | [_,_] | [_,_,_] => none

theorem chunkSpec (p : Packet) (ws : Body) : chunks p = some ws ↔ p = bytes ws := by
  induction p using chunks.induct generalizing ws <;>
    cases ws <;> simp [chunks, bytes, *, Option.map_eq_some_iff, Prod.ext_iff, and_assoc, and_comm]

theorem chunkLength (p : Packet) : (chunks p).isSome = true ↔ p.length % 4 = 0 := by
  induction p using chunks.induct <;> simp [chunks, *] <;> omega

def parse : Packet → Option Fragment
  | [] => none
  | t::p => if h : t.toNat < 6 then (⟨t.toNat,h⟩, ·) <$> chunks p else none

theorem fragmentValid (t : UInt8) (p : Packet) :
    (parse (t::p)).isSome = true ↔ t.toNat < 6 ∧ p.length % 4 = 0 := by
  rw [parse]
  split <;> simp [chunkLength, *]

-- A separate, declarative contract. Filter by tag without changing order.
def parts (fs : List Fragment) (t : Tag) : List Body :=
  fs.filterMap fun f => if f.1 = t then some f.2 else none

def complete (fs : List Fragment) := ∀ t, (parts fs t).length = 2

instance (fs : List Fragment) : Decidable (complete fs) := by
  unfold complete
  infer_instance

abbrev Reports := List (List Nat)

def contract (fs : List Fragment) : Option Reports :=
  if complete fs then some (List.ofFn fun t => (parts fs t).flatten.map value)
  else none

theorem partsAppend (fs : List Fragment) (f : Fragment) (t : Tag) :
    parts (fs ++ [f]) t = parts fs t ++ (if f.1 = t then [f.2] else []) := by
  by_cases h : f.1 = t <;> simp [parts,h]

-- A fold invariant valid at every prefix, for either representation.
theorem prefixFold {α : Type} (step : α → Fragment → α) (inv : List Fragment → α)
    (advance : ∀ fs f, step (inv fs) f = inv (fs ++ [f]))
    (fs pre : List Fragment) : fs.foldl step (inv pre) = inv (pre ++ fs) := by
  induction fs generalizing pre with
  | nil => simp
  | cons f fs ih => rw [List.foldl_cons, advance, ih]; simp

abbrev Counts := Tag → Nat × List Nat

def appendIDs (b : Counts) (f : Fragment) : Counts := fun t =>
  if f.1 = t then ((b t).1 + 1, (b t).2 ++ f.2.map (fun w => (readLE w).toNat))
  else b t

def expectedIDs (fs : List Fragment) : Counts := fun t =>
  ((parts fs t).length, (parts fs t).flatten.map value)

theorem appended (fs : List Fragment) :
    fs.foldl appendIDs (fun _ => (0,[])) = expectedIDs fs := by
  have step : ∀ pre f, appendIDs (expectedIDs pre) f = expectedIDs (pre ++ [f]) := by
    intro pre f
    funext t
    have words : (fun w => (readLE w).toNat) = value := funext fun w => (exactWord w).1
    by_cases h : f.1 = t <;> simp [expectedIDs,appendIDs,partsAppend,h,words]
  have init : expectedIDs [] = fun _ => (0,[]) := by funext; rfl
  simpa only [init,List.nil_append] using prefixFold appendIDs expectedIDs step fs []

def materialise (fs : List Fragment) : Option Reports :=
  let b := fs.foldl appendIDs (fun _ => (0,[]))
  if ∀ t, (b t).1 = 2 then some (List.ofFn fun t => (b t).2) else none

theorem materialSpec (fs : List Fragment) : materialise fs = contract fs := by
  unfold materialise
  rw [appended]
  rfl

-- The model records a sticky structural error. It abstracts error precedence.
inductive Slots where
  | empty
  | first (a : Body)
  | pair (a b : Body)
  | overflow
  deriving DecidableEq

def put (s : Slots) (x : Body) : Slots :=
  match s with
  | .empty => .first x
  | .first a => .pair a x
  | _ => .overflow

def pack : List Body → Slots
  | [] => .empty
  | [a] => .first a
  | [a,b] => .pair a b
  | _ => .overflow

theorem putPack (bs : List Body) (x : Body) : put (pack bs) x = pack (bs ++ [x]) := by
  match bs with
  | [] | [_] | [_,_] | _::_::_::_ => rfl

def insert (b : Tag → Slots) (f : Fragment) : Tag → Slots := fun t =>
  if f.1 = t then put (b t) f.2 else b t

def views (fs : List Fragment) := fs.foldl insert (fun _ => .empty)

theorem occupied (fs : List Fragment) : views fs = fun t => pack (parts fs t) := by
  let inv := fun (xs : List Fragment) t => pack (parts xs t)
  have step : ∀ pre f, insert (inv pre) f = inv (pre ++ [f]) := by
    intro pre f
    funext t
    by_cases h : f.1 = t <;> simp [inv,insert,partsAppend,h,putPack]
  have init : inv [] = fun _ => .empty := by funext; rfl
  simpa only [init,List.nil_append,views] using prefixFold insert inv step fs []

theorem tagCases : ∀ t : Tag, t = 0 ∨ t = 1 ∨ t = 2 ∨ t = 3 ∨ t = 4 ∨ t = 5 := by decide

theorem countTags (fs : List Fragment) :
    (parts fs 0).length + (parts fs 1).length + (parts fs 2).length +
    (parts fs 3).length + (parts fs 4).length + (parts fs 5).length = fs.length := by
  induction fs with
  | nil => rfl
  | cons f fs ih =>
    have tags := tagCases f.1
    unfold parts at *
    rcases tags with h|h|h|h|h|h <;> simp [h] <;> omega

theorem capacity (bs : List Body) : pack bs ≠ .overflow ↔ bs.length ≤ 2 := by
  match bs with
  | [] | [_] | [_,_] | _::_::_::_ => simp [pack]

theorem full (fs : List Fragment) (len : fs.length = 12) :
    (∀ t, views fs t ≠ .overflow) ↔ complete fs := by
  simp only [occupied, capacity]
  constructor
  · intro h t
    have sum := countTags fs
    have := h 0
    have := h 1
    have := h 2
    have := h 3
    have := h 4
    have := h 5
    have tags := tagCases t
    rcases tags with rfl|rfl|rfl|rfl|rfl|rfl <;> omega
  · intro h t
    exact Nat.le_of_eq (h t)

def observe : Slots → List Nat
  | .pair a b => (a ++ b).map fun w => (readLE w).toNat
  | _ => []

def borrow (fs : List Fragment) : Option Reports :=
  let b := views fs
  if ∀ t, b t ≠ .overflow then some (List.ofFn fun t => observe (b t)) else none

theorem borrowSpec (fs : List Fragment) (len : fs.length = 12) : borrow fs = contract fs := by
  by_cases h : complete fs
  · have obs : ∀ t, observe (views fs t) = (parts fs t).flatten.map value := by
      intro t
      rw [occupied]
      dsimp only
      have words : (fun w => (readLE w).toNat) = value := funext fun w => (exactWord w).1
      have ht := h t
      generalize parts fs t = bs at *
      match bs with
      | [a,b] => simp [observe,pack,words]
      | [] | [_] | _::_::_::_ => simp at ht
    simp [borrow,contract,h,(full fs len).mpr h,obs]
  · simp [borrow,contract,h,mt (full fs len).mp h]

inductive Batch where
  | scheduled (strides : List UInt8)
  | external (reports : Reports)
  deriving DecidableEq, Repr

def single : Packet → Option UInt8
  | [s] => some s
  | _ => none

theorem mapSuccess {α β : Type} (f : α → Option β) (ps : List α) (xs : List β)
    (h : ps.mapM f = some xs) : xs.length = ps.length := by
  induction ps generalizing xs with
  | nil => simp at h; simp [h.symm]
  | cons p ps ih =>
    cases ht : f p <;> cases hr : ps.mapM f <;> simp [ht,hr] at h
    rw [← h, List.length_cons, ih _ hr, List.length_cons]

def decode (group : List Fragment → Option Reports) (ps : List Packet) : Option Batch :=
  if ps.length = 6 then Batch.scheduled <$> ps.mapM single
  else if ps.length = 12 then do
    let fs ← ps.mapM parse
    return .external (← group fs)
  else none

theorem materialCorrect (ps : List Packet) :
    decode materialise ps = decode contract ps := by rw [funext materialSpec]

theorem borrowedCorrect (ps : List Packet) :
    decode borrow ps = decode contract ps := by
  unfold decode
  split
  · rfl
  split
  · rename_i len
    cases e : ps.mapM parse with
    | none => rfl
    | some fs => simp [borrowSpec fs ((mapSuccess _ _ _ e).trans len)]
  · rfl

theorem sameReports (ps : List Packet) :
    decode borrow ps = decode materialise ps :=
  (borrowedCorrect ps).trans (materialCorrect ps).symm

theorem six (ps : List Packet) (rs : Reports)
    (h : decode contract ps = some (.external rs)) : rs.length = 6 := by
  unfold decode at h
  split at h
  · cases ps.mapM single <;> simp_all
  split at h
  · cases e : ps.mapM parse with
    | none => simp [e] at h
    | some fs =>
      by_cases ok : complete fs <;> simp [e,contract,ok] at h
      rw [← h]; rfl
  · contradiction

def soundPacket : Packet → Prop
  | [] => False
  | t :: p => t.toNat < 6 ∧ p.length % 4 = 0

theorem mapValid {α β : Type} (f : α → Option β) (ps : List α) :
    (ps.mapM f).isSome = true ↔ ∀ p ∈ ps, (f p).isSome = true := by
  induction ps with
  | nil => simp
  | cons p ps ih =>
    cases ht : f p <;> cases hr : ps.mapM f <;> simp [ht,hr] at ih ⊢
    all_goals exact ih

theorem scheduledValid (ps : List Packet) (size : ps.length = 6) :
    (decode contract ps).isSome = true ↔ ∀ p ∈ ps, p.length = 1 := by
  have singleOk (p : Packet) : (single p).isSome = true ↔ p.length = 1 := by
    match p with
    | [] | [_] | _::_::_ => simp [single]
  simp [decode,size,mapValid,singleOk]

theorem externalValid (ps : List Packet) (size : ps.length = 12) :
    (decode contract ps).isSome = true ↔
      (∀ p ∈ ps, soundPacket p) ∧ ∀ fs, ps.mapM parse = some fs → complete fs := by
  have ok (p : Packet) : (parse p).isSome = true ↔ soundPacket p := by
    cases p with
    | nil => simp [parse,soundPacket]
    | cons t rest => exact fragmentValid t rest
  have good := mapValid parse ps
  simp only [ok] at good
  rw [← good]
  cases e : ps.mapM parse with
  | none => simp [decode,size,e]
  | some fs => by_cases h : complete fs <;> simp [decode,size,e,contract,h]

#print axioms exactWord
#print axioms chunkSpec
#print axioms fragmentValid
#print axioms scheduledValid
#print axioms externalValid
#print axioms six
#print axioms full
#print axioms sameReports
end Wire
