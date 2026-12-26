import Std

namespace Pop32
abbrev B := BitVec 8
abbrev Q := Fin 8 → B
abbrev V := Nat → Q
abbrev RF := Nat → V

def zero : Q := fun _ => 0
def mask : Q := fun _ => 15
def band (x y : Q) : Q := fun j => x j &&& y j
def bxor (x y : Q) : Q := fun j => x j ^^^ y j
def plus (x y : Q) : Q := fun j => x j + y j
-- Bytes of the 16-bit logical shift, low and high in that order.
def shr (x : Q) : Q := fun j =>
  let i := j.val / 2 * 2
  let w := x (Fin.ofNat 8 (i+1)) ++ x (Fin.ofNat 8 i)
  (w >>> 4).extractLsb' (8 * (j.val % 2)) 8

def lookupByte (t : BitVec 128) (j : B) : B :=
  if j.getLsbD 7 then 0 else (t >>> ((j &&& 15) * 8)).setWidth 8

def table : BitVec 128 := 0x04030302030202010302020102010100
def popByte (x : B) : B :=
  ((x >>> 0) &&& 1) + ((x >>> 1) &&& 1) + ((x >>> 2) &&& 1) +
  ((x >>> 3) &&& 1) + ((x >>> 4) &&& 1) + ((x >>> 5) &&& 1) +
  ((x >>> 6) &&& 1) + ((x >>> 7) &&& 1)

set_option maxHeartbeats 2000000
theorem lowByte (x y : B) :
    lookupByte table (x &&& 15) +
    lookupByte table ((((y ++ x) >>> 4).extractLsb' 0 8) &&& 15) = popByte x := by
  unfold table lookupByte popByte
  bv_decide
theorem highByte (x y : B) :
    lookupByte table (x &&& 15) +
    lookupByte table ((((x ++ y) >>> 4).extractLsb' 8 8) &&& 15) = popByte x := by
  unfold table lookupByte popByte
  bv_decide

def pack (x : Q) : BitVec 64 :=
  x 7 ++ x 6 ++ x 5 ++ x 4 ++ x 3 ++ x 2 ++ x 1 ++ x 0
def unpack (x : BitVec 64) : Q := fun j => x.extractLsb' (8*j.val) 8
def tab : V := fun j => unpack (table.extractLsb' (64*(j%2)) 64)
def shuffle (t : V) (x : Q) (l : Nat) : Q := fun j =>
  lookupByte (pack (t (l/2*2+1)) ++ pack (t (l/2*2))) (x j)
def sum8 (x : Fin 8 → Nat) := x 0 + x 1 + x 2 + x 3 + x 4 + x 5 + x 6 + x 7
def sad (x y : Q) : Q :=
  unpack (BitVec.ofNat 64 (sum8 (fun i => (x i).toNat - (y i).toNat + ((y i).toNat - (x i).toNat))))
def addq (x y : Q) : Q := unpack (pack x + pack y)
def pc (x : Q) : Q := unpack (BitVec.ofNat 64 (sum8 (fun i => (popByte (x i)).toNat)))

theorem popByte_bound (x : B) : popByte x ≤ 8 := by
  unfold popByte
  bv_decide
theorem validTable (l : Nat) : pack (tab (l/2*2+1)) ++ pack (tab (l/2*2)) = table := by
  unfold tab
  rw [show (l/2*2+1)%2 = 1 by omega, show (l/2*2)%2 = 0 by omega]
  decide
theorem bytes (x : Q) (l : Nat) :
    plus (shuffle tab (band x mask) l) (shuffle tab (band (shr x) mask) l) =
       (fun j => popByte (x j)) := by
  funext j
  unfold plus shuffle band mask shr
  rw [validTable]
  match j with
  | ⟨0, _⟩ => dsimp only <;> exact lowByte (x 0) (x 1)
  | ⟨1, _⟩ => dsimp only <;> exact highByte (x 1) (x 0)
  | ⟨2, _⟩ => dsimp only <;> exact lowByte (x 2) (x 3)
  | ⟨3, _⟩ => dsimp only <;> exact highByte (x 3) (x 2)
  | ⟨4, _⟩ => dsimp only <;> exact lowByte (x 4) (x 5)
  | ⟨5, _⟩ => dsimp only <;> exact highByte (x 5) (x 4)
  | ⟨6, _⟩ => dsimp only <;> exact lowByte (x 6) (x 7)
  | ⟨7, _⟩ => dsimp only <;> exact highByte (x 7) (x 6)
theorem bytesRev (x : Q) (l : Nat) :
    plus (shuffle tab (band (shr x) mask) l) (shuffle tab (band x mask) l) =
       (fun j => popByte (x j)) := by
  rw [← bytes x l]
  funext j
  exact BitVec.add_comm _ _
theorem sadLeft (x : Q) :
    sad zero (fun j => popByte (x j)) = pc x := by
  simp [sad, zero, pc]
theorem sadRight (x : Q) :
    sad (fun j => popByte (x j)) zero = pc x := by
  simp [sad, zero, pc]

-- Integer register numbers name physical YMMs, including XMM aliases.
-- Qword positions 0..3 are observable. Memory offsets count qwords.
inductive Op where
  | load (d off : Nat)
  | clear (d : Nat)
  | rot93 (d a : Nat)
  | blendC0 (d a b : Nat)
  | ins1 (d a b : Nat)
  | halves31 (d a b : Nat)
  | interLow (d a b : Nat)
  | interHigh (d a b : Nat)
  | xorQ (d a b : Nat)
  | andQ (d a b : Nat)
  | shift4 (d a : Nat)
  | shuf (d a b : Nat)
  | addB (d a b : Nat)
  | sadB (d a b : Nat)
  | addQ (d a b : Nat)

def put (r : RF) (d : Nat) (v : V) : RF := fun i => if i == d then v else r i

def step (x : Nat → Q) (r : RF) : Op → RF
  | .load d off => put r d (fun l => x (off+l))
  | .clear d => put r d (fun _ => zero)
  | .rot93 d a => put r d (fun l => r a ((l+3)%4))
  | .blendC0 d a b => put r d (fun l => if l == 3 then r b l else r a l)
  | .ins1 d a b => put r d (fun l => if l < 2 then r a l else r b (l-2))
  | .halves31 d a b => put r d (fun l => if l < 2 then r a (l+2) else r b l)
  | .interLow d a b => put r d (fun l => r (if l%2 == 0 then a else b) (l/2*2))
  | .interHigh d a b => put r d (fun l => r (if l%2 == 0 then a else b) (l/2*2+1))
  | .xorQ d a b => put r d (fun l => bxor (r a l) (r b l))
  | .andQ d a b => put r d (fun l => band (r a l) (r b l))
  | .shift4 d a => put r d (fun l => shr (r a l))
  | .shuf d a b => put r d (fun l => shuffle (r a) (r b l) l)
  | .addB d a b => put r d (fun l => plus (r a l) (r b l))
  | .sadB d a b => put r d (fun l => sad (r a l) (r b l))
  | .addQ d a b => put r d (fun l => addq (r a l) (r b l))

def run (x : Nat → Q) (r : RF) (ops : List Op) : RF := ops.foldl (step x) r
theorem bandMask (x : Q) : band mask x = band x mask := by
  funext i
  exact BitVec.and_comm _ _
theorem packUnpack (x : BitVec 64) : pack (unpack x) = x := by
  unfold pack unpack
  simp
  bv_decide

def byteBits (x : B) := (List.range 8).map x.getLsbD
theorem byteCorrect : ∀ x : B, (popByte x).toNat = (byteBits x).count true := by
  decide +kernel

def wordBits (x : Q) :=
   byteBits (x 0) ++ byteBits (x 1) ++ byteBits (x 2) ++ byteBits (x 3) ++
   byteBits (x 4) ++ byteBits (x 5) ++ byteBits (x 6) ++ byteBits (x 7)

theorem pcCorrect (x : Q) : pack (pc x) = BitVec.ofNat 64 ((wordBits x).count true) := by
  simp only [pc, packUnpack, wordBits, List.count_append, sum8, byteCorrect]

theorem addCorrect (x y : Q) : pack (addq x y) = pack x + pack y :=
  packUnpack _

end Pop32
