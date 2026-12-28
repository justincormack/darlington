import Doppio.Bytes.Decode
open Doppio.Bytes Kraken.X64

-- Accept straight-line code, direct PC-relative transfers and ordinary returns.
def flow35 : Decoded → String × Int64
  | .jcc _ rel => ("jcc", rel)
  | .instr (.regular _ _ (.call (.rel (.int64 rel)))) => ("call", rel)
  | .instr (.regular _ _ (.jmp (.rel (.int64 rel)))) => ("jmp", rel)
  | .instr (.regular _ _ (.call _)) | .instr (.regular _ _ (.jmp _))
  | .syscall => ("unsupported", 0)
  | .instr (.regular _ _ .ret) => ("ret", 0)
  | _ => ("next", 0)

partial def walk35 (pc : Nat) (bs : List Nat) : IO Unit := do
  if bs.isEmpty then return
  let some (d, n) := decode bs
    | throw (IO.userError s!"unsupported or truncated encoding at {pc} in {bs.take 15}")
  let (tag, rel) := flow35 d
  if n == 0 || n > 15 || n > bs.length || tag == "unsupported" then
    throw (IO.userError s!"unsupported control or length at {pc}: {repr d}")
  IO.println s!"row {pc} {n} {tag} {rel} {((repr d).pretty 10000).replace "\n" " "}"
  walk35 (pc+n) (bs.drop n)

def boundary35 (bs : List Nat) : Option (Nat × String × Int64) :=
  (decode bs).map fun (d, n) => (n, flow35 d)
