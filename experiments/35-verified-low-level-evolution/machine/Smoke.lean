import Doppio.Bytes.Decode
import Kraken.X64.Semantics
open Kraken.X64 Doppio.Bytes

instance : Kraken.Labels := ⟨fun _ => none⟩

-- Constants are relative to the first byte of the linked .probe.
def code35 : List Nat :=
  [83, 232, 2, 0, 0, 0, 91, 195, 72, 137, 248, 49, 210, 72, 1, 240, 72, 131, 210, 0, 195]

def step35 (base : Int64) (s : MachineState) : Except String MachineState := do
  let some (.instr i, n) := decode (code35.drop (s.pc - base).toBitVec.toNat)
    | throw "bad fetch"
  let after := s.pc + Int64.ofNat n
  (i.interp s.data ⟨s.pc, after⟩
    (fun d => .done ⟨d, after⟩) (fun pc d => .done ⟨d, pc⟩)).run 0

def trace35 (base : Int64) (x y : UInt64) : Except String Bool := do
  let stack := Mem.storeInt ((List.replicate 16 (0 : UInt8)).At 0xff8) 0x1008 8 0x2222
  let mut s : MachineState := ⟨{regs := {rdi := x, rsi := y, rsp := 0x1008, rbx := 91},
                                  dmem := stack}, base⟩
  for offset in [0,1,8,11,13,16,20,6,7] do
    if s.pc != base + Int64.ofNat offset then throw "wrong PC"
    s ← step35 base s
  let r := s.data.regs
  return s.pc == 0x2222 && r.rsp == 0x1010 && r.rbx == 91 &&
    r.rax.toNat + 2^64*r.rdx.toNat == x.toNat + y.toNat

def test35 (base : Int64) : IO Unit := do
  let cases : List UInt64 := [0, 1, 42, 0xffffffffffffffff]
  for x in cases do
    for y in cases do
      match trace35 base x y with
      | .ok true => pure ()
      | _ => throw (IO.userError "Kraken probe failed")
  IO.println "16 Kraken traces passed"

def reg35 (r : Reg64) : RegOrMem .W64 := .reg (.low r .W64)
def ins35 (op : Operation .W64) (n : Nat) : Option (Decoded × Nat) :=
  some (.instr (.regular .W64 .W64 op), n)

theorem probe_decode35 :
    decode (code35.drop 1) = ins35 (.call (.rel (.int64 2))) 5 ∧
    decode (code35.drop 7) = ins35 .ret 1 ∧
    decode (code35.drop 13) = ins35 (.add (reg35 .rax) (.regOrMem (reg35 .rsi))) 3 ∧
    decode (code35.drop 16) = ins35 (.adc (reg35 .rdx) (.imm (.int64 0))) 4 ∧
    decode (code35.drop 20) = ins35 .ret 1 := by
  exact ⟨rfl, rfl, rfl, rfl, rfl⟩

#print axioms probe_decode35
