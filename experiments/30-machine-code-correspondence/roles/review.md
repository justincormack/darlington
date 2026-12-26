# Independent review of the 34 main loops

[Bindings and entry premises](protocol.md) · [Operand review](review.py) · [Instruction records](review.json.gz) · [Replay costs](review.csv)

All 68 placements met the conditional local relation under the evaluator's instruction rules. Each required the evaluator's manually supplied boundaries and register map. This is a check on what the machines could establish with those premises. It cannot credit an author's missing, unsound or unsupported argument. I worked from the exposed corpus, before seeing the author submissions. This was outside both search routes.

| Actual property | Observations across both placements |
| --- | --- |
| Input words per iteration | 4 in 8 links, 8 in 10, 12 in 2, 16 in 34, 24 in 4, 32 in 10 |
| Back edges | 34 JBE, 16 JNE, 10 JB, 8 JAE |
| Table | 38 byte-index links, 30 dword-index links. Two byte strings in total |
| Instructions from header through branch | 3,510 instances of 24 mnemonics including 274 permutes and 274 population counts |
| Modular contributions | 246 compare-and-mask operations and 28 sign-controlled blends |

## Review of instruction effects

The evaluator uses GNU objdump's Intel-syntax decoding. The listed bytes of every instruction must match the file-backed executable segment and form one contiguous path. The back edge must target the designated header and fall-through must reach the next instruction. Every role used by this review comes from the [independent mapping](roles.json), including the original widths in the [protocol](protocol.md). The RIP-relative table reference and file-backed read-only segment must agree with the bound address. The table register's value on entry is still a premise.

* **Words and masks.** Interpret VMOVDQU reads at the symbolic input address plus exactly 32 bytes per group. Require a bijection between loads and consecutive groups. VPSLLQ by 63 keeps only the low bit at each sign. VMOVMSKPD places these four signs in increasing lane order in the low nibble, clearing the high bits. The resulting four-bit mask is specific to that group. POPCNT of this mask is its count in 0–4. Each group keeps its own symbols, so no assumption relates consecutive masks.
* **Addressing and writes.** The row address is exactly base + 8 × index width × mask. Check VPMOVZXBD reading eight bytes, or a full dword row via VMOVDQU or a 32-byte aligned VMOVDQA. For all 16 masks the low three bits consumed by VPERMD must select the two ordered dwords of every retained word. The operand supplying the input must be that same group. Require each packed store to target the next cursor in input order. At group j indexed from zero the cursor is c plus the sum of earlier group counts, at most i + 4j. Its 32-byte store ends by i + 4j + 4 ≤ i + k ≤ n in word units. Later stores cannot alter committed slots. No access relies on 32-byte aligned input or output.
* **Sum.** VPCMPGTQ with zero on the left and the shifted sign on the right returns all ones exactly when the input is odd. VPAND retains the corresponding input bits. Equivalently VBLENDVPD chooses between zero and that group by signs. Record each group's contribution to VPADDQ as a formal term. Require the multiset over the exiting sum registers to contain every entering term and each group's term exactly once. This uses the homomorphism from lane addition to horizontal sum modulo 2⁶⁴. It works with AD2's two accumulators and with reassociated intermediate sums.
* **Register and memory state.** Compose MOV, LEA, ADD, SUB, DEC, clear-by-XOR, VPXOR and scale-by-32 SHL effects. The integer forms are affine over block counts, addresses, cursor, masks and group counts. Equal forms imply equal machine results modulo 2⁶⁴. Narrow aliases require a nonnegative bound below 2³² including their results, and a 32-bit write replaces the entire integer register. Inputs to every read must already have a meaning except for zero idioms. Reject unsupported widths. Check every named role against the next state, including live-through constants, and the additional R10 exit handoff. Writes to saved registers require the documented save premises. No instruction in these bodies changes RSP or touches the stack. No store other than the nominated packed stores is supported.
* **Branch.** Record the relevant flags of CMP or SUB, or ZF from ADD or DEC. MOV, LEA and these vector instructions leave integer flags unchanged. Invalidate stale flags for XOR, POPCNT and SHL. Take n = kq + r and i = kp with 0 ≤ r < k. For each residue the exit domain is the segment q = p + 1. The continuation domain is the triangle 0 ≤ p ≤ q − 2 with q ≤ floor((131072 − r)/k). Their vertices give exact extrema of affine integer expressions. Check the operands of unsigned comparisons fit 64 bits and the signed mathematical difference has the required sign throughout each domain. JNE requires a nonzero difference modulo 2⁶⁴ on the continuing domain and zero on exit. This also handles 9874dd, where the last subtraction can borrow and the outgoing counter then wraps.

The Python code checks each use under these interpretations. It makes 1,096 symbolic residue passes over the 68 loops. It keeps the ordered instruction list, exit address, table digest, and one compact state summary for the last residue per link. Review relies on the stated rules, GNU decoding, ELF mapping, Python and the frozen live-ins. It supplies no theorem about the decoder or a universal x86 transition system. It cannot establish initialisation, final reduction, the cleanup loop or the complete caller interface.

## Controls and limits

The same review left open every one of the 17 [in-region faults](../faults/manifest.csv). This includes refusals on unsupported instructions. The independent fault witnesses determine actual errors. All three out-of-region faults passed locally, as expected. Of eight valid edits, five passed automatically. The other three have simple explanations from inspection of the linked edits.

| Valid edit left open | Additional local reasoning |
| --- | --- |
| scratch | The byte store writes at the current uncommitted cursor before an in-bounds full-width store there. R11D is overwritten by POPCNT before use |
| identity | VPSHUFD with immediate 0xe4 selects dwords 0,1,2,3 within each half. Shifting a four-bit mask by five retains all set bits, so its population count is unchanged. The EAX cursor remains in range |
| signs | VMOVMSKPD can extract the same four signs from the all-ones comparison result |

No widening of the automatic rules was made to admit these edits.

## Effort and replay

Independent interpretation and implementation started around 14:52:19 UTC on 26 December 2026. The first pass over all links finished at 14:56:08. Checking controls, tightening width and saved-register conditions and recording the results took until 14:57:04, about 285 seconds in total including tool waits. Reading back the rules, summarising the corpus and replaying the checks through 14:57:21 added 17 seconds. These 302 seconds of shared evaluator work overlap the author sessions. [Sidecar preparation](protocol.md) is separate. The recorded run took 1.742 seconds for the 68 originals and 2.273 seconds including controls. Individual original checks ranged from 9 to 55 ms, median 23 ms, with the disassembler included. GNU time gave 2.01 user and 0.31 system CPU seconds including startup.

Rebuild the [links](../cases/) and [mutants](../faults/), then run `python3 hints.py` and `python3 review.py` from this directory with assertions enabled. The second command recreates every recorded result, checks original and mutant identities, and compares the full decompressed payload. Use `--record` in a separate checkout only to collect new data. Python 3.13, GNU objdump 2.44 and pyelftools 0.32 were used.
