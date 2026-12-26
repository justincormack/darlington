The interface sidecar is the caller's contract. The input is borrowed
and immutable. The output has exactly n slots. At the head of .Lgroup and .Lword in
the supplied code r8 elements have been examined, rax is the number
emitted and rdx the sum of that prefix. 0 <= rax <= r8 <= rsi. The live
output pointer is rcx. At .Ldone the count and sum are live.

Static obligation for assembly trials with this sidecar
- Keep the given interface. Preserve each listed 64-bit GPR on every path.
  Use exact LIFO push and matching pop before returning. No explicit rsp
  writes or stack-relative operands in the supported subset.
- Branches within work, caller-saved temporaries, callee-saved registers
  bracketed by saves, ordinary integer and many vector operations supported.
  Helper calls, implicit register operations and indirect control can be
  unknown. Intentional writes through data pointers must never alias saves.
- A balanced stack alone gives no bound on data accesses. Use unaligned
  loads for vectors, unless stronger alignment has been established.
