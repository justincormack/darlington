# Fixed library contract

This control combines the [original API](../../35-verified-low-level-evolution/library/api.md),
[multiply-add](../../35-verified-low-level-evolution/library/change.md) and
[alias change](../../35-verified-low-level-evolution/library/alias.md).
All calls terminate. Each V is two consecutive little-endian 64-bit unsigned words
low then high, aligned to eight bytes. Let B = 2^64 and M = B².
The pair denotes low + B × high. All bit patterns are valid. Arithmetic, including
subtraction, reduces modulo M. The length of a reduced value is zero for zero,
one for 1 through B−1 and two otherwise.

Each routine takes p pointing to the stated number of consecutive, initialised,
readable values. The first seven preserve all caller memory.

| Symbol | Values in p | Result |
|---|---|---|
| vlen | a | canonical length |
| vcmp | a, b | 0 for less, 1 for equal, 2 for greater |
| vadd | a, b | V(a + b) |
| vsub | a, b | V(a − b) |
| vmul | a, b | V(ab) |
| vmadd | a, b, c | V(ab + c) |
| poly | x, a, b, c | V(ax² + bx + c) |
| client | x, a, b, c | finish(poly(p)), disjoint output |
| add_into | a, b | finish(vadd(p)), disjoint output or exactly p |

The last two take two more arguments, out and an unsigned 64-bit capacity.
The destination always has storage for two aligned writable words. Partial
overlap is excluded. Use initial operand values even for in-place addition. First
reject capacities above two with 255. Next reject any result requiring more
words than capacity with 254. Neither error may perform any store to caller
memory. Otherwise return the canonical length and write exactly that many
low words, once each. Preserve unused words, remaining inputs and other
caller memory. No races, conflicting live references, wrapped regions or
overlap with code, return storage or the private stack. Normal mapped memory
only. Supply up to 256 bytes of available stack below entry. No heap, writable globals,
worker loops, external helpers or dispatch. Only client calls poly.

## Linux entry and return

| Boundary | AMD64 SysV | Arm64 AAPCS64 |
|---|---|---|
| p, out, capacity | RDI, RSI, RDX | X0, X1, X2 |
| Scalar | RAX | X0 |
| Pair low, high | RAX, RDX | X0, X1 |
| Return | [RSP], RSP advances 8 | X30, SP restored |
| Entry alignment | RSP + 8 divisible by 16 | SP divisible by 16 |
| Preserved GP | RBX, RBP, R12–R15 | X19–X29, also preserve X18 here |
| Other | DF clear at both boundaries | low 64 bits of V8–V15 untouched |

No hidden result pointer. The [C harness](harness.c) uses the same
16-byte C structure, 8-byte alignment and prototypes on both targets.
The Rust entry uses a const raw p for add_into. It accepts the exact
alias without overlapping live Rust references. Its safety obligations
are caller preconditions. The remaining value workers receive shared
references without writable aliases. Only the AMD64 C adapter uses
vector registers, with baseline SSE2 instructions.
