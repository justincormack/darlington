# Independent audit of the scored links

**I found an ABI violation both checkers accept in a synthetic Arm64 worker.** The required manual restriction to scalar forms excludes it. I found no such violation in the submitted workers. My assessment supports the positive `step` verdicts on these exact bodies under the [contract](contract.md) and assumptions below. No client has a complete machine proof.

## Counterexample and scope

In a memory copy of `build/early/Cbase/aarch64/bench0`, replace the redundant second `mov x7,#0` at `step+0x3c` (bytes `070080d2`) by `ldr d8,[x1,x10,lsl #3]` (`28786afc`). For n = m = 1 with A[0] different from the incoming D8, the caller loses the preserved low 64 bits of V8. The extra read is an aligned, in-range, eight-byte load before the store. LDR passes the mnemonic filter, and neither checker tracks the preserved vector registers. Both accept eight paths, three visiting that instruction. The [reproducer](review/control.py) and [result](review/control.log) use the original maps. I did not execute the mutant. The driver's GPR sentinels cannot detect this clobber.

This is a false acceptance by the automated checks in isolation. The [scoring rule](scored.md) requires additional inspection of operand forms. All actual Arm64 leaves use ordinary scalar registers, no vector operands, X18 or stack accesses. Keep the original verdicts tied to those bodies. Require explicit operand checks on new code, including implicit state, writeback and preserved registers. A later guard is a separate intervention.

## Replay

I checked the existing zero and 32-byte layouts against the four sets of source and ELF digests, symbol addresses and sizes and recorded body bytes. Each symbol occupies a single load mapping with execute permission. I found no relocation into it. [GNU disassembly](review/disassembly.log) and Capstone agree on instruction boundaries and bytes throughout. I reran both original checkers with the indicated maps. All successful path records matched apart from times. Refusals matched by exception prefix. The repaired feasible traces include every decoded instruction other than some padding NOPs.

| Group | Link records | Frozen accepts | Frozen paths | Repaired accepts | Repaired paths |
|---|---:|---:|---:|---:|---:|
| Early | 52 | 28 | 208 | 52 | 426 |
| Late | 56 | 34 | 302 | 40 | 370 |
| Fresh | 6 | 2 | 12 | 6 | 40 |
| Transfer | 28 | 16 | 116 | 18 | 128 |
| Total | 142 | 80 | 638 | 116 | 964 |

Counts include references, repeats, attempts, and both placements. There are 31 distinct worker byte strings. See [main replay](review/check.log), [transfer replay](review/transfer.log) and [counts](review/inspect.log). From this directory use `taskset -c 5 ../../.lake/e35env/bin/python` with `review/check.py early late fresh`, then `review/check.py transfer`, `review/compare.py` and `review/control.py`. The checker replay appends disassembly. The repair freeze hashes matched and [controls](review/controls.log) reproduced exactly.

Early refusals involved PUSH on AMD64 and CINC, CSINC or UXTB on Arm64. Both fresh bodies need the repair. Repaired AMD64 refusals remain for the 299-byte A worker (missing frame in its map), Atune and Dshift (segment overrides on alignment NOPs), R0/R1/R3 (frames) and R2/R4 (alignment NOPs). These are the first obstacles encountered. They leave obligations open. Accepting those NOPs alone would not establish the maps or later obligations. In particular Afinal has no AMD64 leaf proof. Dfinal passes both checks on both targets.

## Manual bridge

I reviewed the [pilot argument](pilot-review.md) and [repair](repair/report.md) against the instructions and maps. For each segment, unspecified registers and incoming flags remain arbitrary. Direct branches exhaust the two possible successors, with the machine PC checked against them. Each return must consume exactly n words. Positive store counts decrease n − i, while zero-store transitions between cuts strictly increase a finite rank. The ten locally infeasible repaired paths all duplicate A's +158 branch string 000, requiring a positive even tail of length one. Feasibility here concerns a segment's entry invariant. It does not establish global path reachability.

* AMD64 saves at most R14 and RBX together, or a single RBX or RBP. The exact push/pop forms, symbolic RSP equalities, separate entry-value slots and LIFO checks support the private-stack argument, including C's frame-pointer restore. Return uses the original slot and advances RSP by eight. No admitted leaf changes DF. A's paired prefix can discharge an odd final word before the exact-m join. Its rank can then advance to the paired tail without a store.
* D's tuned AMD64 cut at +0xb7 holds the bit in RAX. Subtracting six tests whether a full block remains. On borrow, adding seven and decrementing recovers the original remainder modulo 2⁶⁴. BT restores carry and DEC preserves it. On the full path the six ADCs use three pairs of loads before the corresponding stores. SETB saves the outgoing bit before loop control. Transfer M0–M3 use JRCXZ on the full RCX without disturbing CF. M4 uses INC/DEC. SETB returns a zero-extended bit because the higher bytes stayed zero.
* Arm64 CINC increments on carry, CSINC with LO selects the first operand on no carry and one otherwise, and UXTB zero-extends the low byte. Two successive additions of two limbs and a bit cannot both overflow. W writes clear high bits. The masked 13-bit index covers the full range through 4097. Post-indexed loads and stores use distinct data and base registers. In fresh, CMN initializes C to zero, non-setting control preserves it and the final CINC uses X6 = 0.

Project private stack effects away from the aligned word heap. Instantiate each segment's independent symbolic words with the corresponding current input values. Effective addresses and bounds are checked symbolically even though the interpreter selects words at concrete representative addresses. Read-only sharing specializes a universal equality. With D = A and B separate from D, no read revisits the overwritten prefix. Earlier loads of future words still agree with the heap immediately before those stores.

Inside an unrolled segment take the carry after each store to be the mathematical bit from the widened sum, even when it has no dedicated register there. The total is at most 2⁶⁵ − 1. Store order, low word, absence of other public writes and the outgoing bit at each cut or return supply the per-word `Store` relation. Nonwrapping regions justify `no_wrap`. Then `address_trace`, `Result.parts` and `Result.eq_worker` give the sum, frame and worker identity. This argument trusts normal ABI entry and return, private mapped stack, ordinary memory, ELF loading, decoder and Triton semantics, Python path and query construction, solver answers, manual projection and the Lean kernel. [Lean replay](review/lean.log) succeeded with standard axioms. Lean does not consume these binaries or proof queries.

## Clients and tests

I inspected the common client, driver and sampled helper sources including both final folds and commit routines. The oracle uses exact bounded column arithmetic. Even 4097 maximal terms plus incoming carry fit below 2⁷⁷, and a final spare limb suffices. Alias tests use operand zero with adequate backing and repeat a different row for shared inputs. The caller validates before folding, uses separate scratch, and delays the first output store until after the capacity check. A and D extend the initialized span before addition and trim only at the end. Nonnegativity and the full sum bound exclude a carry past 4097 words.

I reran [28 correctness checks](review/oracle.log) at seed 360800 covering Abase, Bdual, Cdual, Dbase, Afinal, Dfinal and fresh on both layouts and architectures. All matched, using native AMD64 and emulated Arm64. Guard pages and snapshots sample access order and final effects. The abstract fixed-width fold and patches leave the linked caller's changing span, validation and access traces, ABI, stack and termination to be verified separately. I did not rerun timing.

## Cost

One reviewer on 28 December 2026, starting approximately 13:31:24 UTC. Main and transfer replays took 44.66 and 7.09 seconds, oracle 24.00, repair controls 1.49, Lean 1.19 and the decoder comparison 0.78, all included in elapsed time.
End 13:35:24 UTC, approximately 240 seconds.
