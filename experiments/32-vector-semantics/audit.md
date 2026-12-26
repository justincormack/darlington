# Independent review of the public pair loops

**Verdict.** The two local steps agree with the pair contract under the header maps in `public.py`, the verifier's nonwrapping bound and the stated machine assumptions. Credit the Lean replay for the projected vector expressions. The scalar argument and the connection to `Group32.Counts` still rely on review. This audit covers only R1 and R3, each at 0 and 32. It gives no function result or evidence about other cases.

## Object and header bindings

I checked `worker` in the symbol tables, load segments, disassembly, RIP references and bytes in the four public shared objects. Symbol addresses are 0x2000 and 0x2020. The two placements have identical bytes from each header through its branch. No relocations were present. All vector operations in these bodies use VEX. Assume normal x86-64 AVX2 execution with the given readable buffers and unchanged code and constants.

| Obligation | R1 | R3 |
|---|---|---|
| Inclusive instruction offsets from worker | 0x60 through 0x156, 48 vector + 3 scalar/control | 0x90 through 0x275, 101 vector + 3 scalar/control |
| Mask and table, ELF virtual addresses | YMM2 at 0x3040, YMM3 at 0x3050 | YMM1 at 0x3068, YMM2 at 0x3070 |
| Zero for SAD | YMM1, cleared by VEX XMM XOR before the header | YMM14, cleared by VEX XMM XOR at 0x18a inside the group |
| Input word offsets from i, inclusive | 1 through 16 via RDI + 8 RAX + 8 + 32t for t = 0…3 | 1 through 32 via RAX − 128 + 32t for t = 0…7 |
| Boundary qword, lane 3 | YMM0, from x[i] to x[i+16] | YMM3, from x[i] to x[i+32] |

On the entry path to each main loop the broadcasts use four 0f bytes and `00010102010202030102020302030304` repeated into each 128-bit half. The initial word is broadcast and the accumulator registers cleared. These observations agree with the hypotheses. The verifier assumes constants and roles. The kernel finds candidate constants by linear inspection, which cannot establish that each definition reaches the header. Its minimum-load normalization also assumes that the first word is x[i+1]. Each load here reads four consecutive qwords, so expand each start in `verify.reads` to four offsets. No stores, stack effects or other memory accesses occur in either body.

## Progress and handoff

* R1 advances RAX from i by 16. CMP with R8 sets ZF exactly at the last full group since R8 is 16 floor(m/16) and i is a legal multiple of 16. JNE therefore means i+32 ≤ m. RCX, R8, RDX, RDI and RSI retain m, the rounded count, the remainder, the base and the rounded cursor. The reduction reads YMM4–7 and the tail can extract YMM0 lane 3.
* R3 advances RAX by 256 from base + 8i + 136. The **second** ADD, of −8 to R10, supplies ZF. The remaining value is 8 floor((m−i−32)/32), so JNE means i+64 ≤ m. RAX is modular and dead on exit. RDX and R9 retain total and processed four-word groups, R8 and RCX the leftover groups and words, RDI and RSI the base and rounded cursor. The reduction reads YMM4–5 and extracts YMM3 lane 3 for cleanup.

Both exits overwrite flags before any further conditional use. The checker assumes base + 8(m+1) < 2^64. If the contract allows an exclusive end equal to 2^64, that endpoint is outside this SMT claim. No proof of short paths, reduction, tails, ABI or all-path entry follows from these handoff checks.

## Lane semantics and composition

For lane l in 0…3 let P(j) count differing bits in x[i+j] and x[i+j+1]. Each output adds to its own incoming qword modulo 2^64. R1 register 4+a adds P(4a+l) for a in 0…3. R3 register 4+a adds P(16a+4l+t) summed over t in 0…3 for a in 0…1. Thus incoming terms occur once each and the new terms partition 0…k−1. Associativity and commutativity modulo 2^64, XOR symmetry and the prefix split give the required collective sum.

I checked the blend selects the last qword, 0x93 selects lanes 3,0,1,2, and R3 uses low-half inserts, high-half selection 0x31 and independent unpacks within halves. The lookup proof handles the neighboring byte in each 16-bit shift, both nibble masks and half-local shuffles. Byte sums are at most 8 and SAD against zero gives at most 64 in each qword. Only qword accumulation needs modular reasoning.

I ran the symbolic vector rules in isolation on the bodies and checked those formulas and carry. System Python lacked Z3, so I reviewed scalar logic algebraically without rerunning the imported solver. I regenerated the Lean source in memory for both layouts, checked equality across placements, and ran each distinct proof together with the model using Lean on stdin.

## Reuse risks and remaining review

* **Table identity is lost in the symbolic rules.** In the reviewed `verify.py` (SHA-256 prefix `ccfb68b3657b`), `vpermq` with immediate 0 on a lookup table returns four unchanged `lut` tags. The real second qword differs from the first. Both the shuffle and live-constant checks could accept a corrupted table. Neither body moves the table. Track the two qword identities, or reject transformations of the table before generalizing. The Lean projection uses actual table bytes and checks the resulting expressions.
* Symbolic replay reinterprets the object. Its step and SAD lists alone omit operands, immediates and object identity. Keep assertions enabled, bind the file and maps separately and check the nominated live registers against consumers. The Lean receipt binds file, decoder inputs, projected operands, model, checker and contract. Its theorem about a register is checked against execution of that projected program, so a proposed expression must match the physical destination.
* The concrete permutation theorems concern lists supplied by Python. Extraction from the lane statements, the link between the byte list and Group32 bits, the modular sum argument, and equality of header roles across the two checkers remain trusted. Neither checker establishes the other's hypotheses. Review the ELF mapping, decoder, projection, model and renderer as shared dependencies. `#print axioms lane4_0` in both runs reported the native `bv_decide` dependencies of lowByte and highByte. Include Lean's native evaluation path in trust. Coverage and carry used only standard Lean axioms.
* On a new matching group, replay removes repeated derivation of individual lane expressions, nibble arithmetic, carry and constant equations. The symbolic pass also checks addresses and progress for the supplied map. Recheck the selected region, actual entry bindings, memory and flags, map agreement, all live outputs and their consumers, and the remaining function paths.

## Review time

Approximate elapsed seconds by primary obligation, 2026-12-26 UTC, one reviewer. Includes short tool waits. The two cases share the review and proof checks.

| UTC interval | Seconds | Primary obligation |
|---|---:|---|
| 16:57:10–16:57:25 | 15 | Scope, contract and verifier premises |
| 16:57:25–16:57:43 | 18 | Objects, operands, constants, flags and handoff |
| 16:57:43–16:58:03 | 20 | Lane equations, load and role correspondence |
| 16:58:03–16:58:31 | 28 | Lean replay, dependencies and certificate validation |
| 16:58:31–16:58:50 | 19 | Symbolic rules, coverage and control checks |
| 16:58:50–16:59:17 | 27 | Mapping, trust and scope cross-check |
| 16:59:17–17:00:30 | 73 | Record findings and verify reviewed file versions |

Total 200 s including 127 s of direct review. Reviewed kernel SHA-256 prefixes were `b1a2f24d4cf1` for check.py and `bacd7ca61624` for Pop32.lean.
