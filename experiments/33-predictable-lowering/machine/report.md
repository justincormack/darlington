# Bounded Machine IR pilot

[Limits](freeze.md) · [replay](pilot.py) · [machine evidence](artifacts.json.gz) · [public guards and timing](public.json.gz).

The author saw public E28 examples and no primary timings. UTC on 26 December 2026, elapsed including tool waits.

| Activity | Window | Attempts and result |
|---|---|---|
| Inspect | 17:29:07–17:29:51, 44 s | Both restarts worked first try. Two incidental retries, python → python3 and .text.work → .text for objcopy. |
| Edit | 17:29:51–17:30:01, 10 s | One substitution accepted first try. |
| Author | 17:30:07–17:30:46, 39 s | Complete handwritten worker, first compile passed, strategy mismatch. |
| Repair | 17:32:16–17:32:33, 17 s | One change, first compile passed. Even charging the intervening gap gives 146 s within the 240 s cap. |

## Public replay and edit

[scan.bc](scan.bc) is F.bc from the [E28 AVX2 scan](../../28-compiler-decomposition/backend/vector.rs). All routes use rustc 1.99.1's llc 23.1.1, x86-64-v3, PIC, O3, machine verification and default greedy allocation.

| Route | SHA-256 prefix | .text B | Reachable B | wall / CPU ms |
|---|---|---:|---:|---:|
| Uninterrupted | 099adac4 | 770 | 763 | 17.36 / 17.01 |
| Before greedy | 6d6e6924 | 751 | 744 | 14.01 / 13.63 capture, 14.20 / 13.97 restart |
| After virtregrewriter | 099adac4 | 770 | 763 | 13.12 / 12.83 capture, 13.88 / 13.55 restart |
| Edited physical | fbb1ad17 | 770 | 763 | 13.46 / 13.23 restart |

Single-process samples include startup. The virtual restart changed code and layout. Of 751 common offsets, 500 bytes differ, including shifts. The physical restart reproduces the entire baseline object. Each linked graph has 182 reachable instructions, no calls, six saved registers (48 bytes), no stack data spills, twelve shuffles, six byte adds and six SADs. The virtual snapshot declares 68 VR256, 39 VR128 and 116 integer registers. The physical edit swaps the two killed sources of one VPADDBYrr at offset 0x163. Byte addition commutes modulo 256. Both last uses, register classes, destination alias, implicit state, memory effects and successors are preserved. Two bytes change (c4 41 35 fc cd → c4 41 15 fc c9).

All three distinct objects passed E28's independent ABI, guarded data and alternate-stack tests. Public warm median ratios against uninterrupted execution follow. Each cell has 5/5 seed ratios ≤1.05 except one with 3/5 (unresolved). All sibling busy deltas were zero. Identical objects share one timing.

| Route | Pad | Random | Short | Aligned | Repeated |
|---|---:|---:|---:|---:|---:|
| Virtual | 0 | 1.0015 | 1.0009 | 1.0002 | 0.9985 |
| Virtual | 32 | 1.0011 | 1.0395 (3/5) | 0.9991 | 0.9998 |
| Edited physical | 0 | 0.9998 | 1.0018 | 1.0002 | 0.9979 |
| Edited physical | 32 | 1.0002 | 0.9997 | 1.0014 | 0.9992 |

## Independent construction

[transition.mir](transition.mir) supplies both machine functions, their module declarations (unreachable IR stubs), live-ins, register classes, tied two-address arithmetic, conditions, successors, aligned 64-bit loads and SysV return. E28 scaffolding included target strings, live-in syntax, call-frame pseudo-instructions, clobber mask and implicit stack/shadow-stack operands. No T shell or emitted T body was used. Mutable virtual registers start before greedy. This delegates allocation, rewriting, callee saves, frame alignment, placement and encoding and accepts responsibility for earlier instruction choices. The internal 9-byte helper uses XOR, POPCNT and RET.

The first build loads two adjacent words per pair. It passes functional samples but misses the primary requirement of carrying the previous word. [carry.mir](carry.mir) guards the initial load, then carries the new word in r12 through each call. This saves one input load per subsequent pair and increases the frame. Both retain the required noinline helper with one call site. In both cases the physical restart produces the identical object. No allocator data spills occur. Stack operations save registers, align the call and push the return address. Entry-relative peak includes the nested return address.

| Diagnostic | Object prefix | work B | Peak B | wall / CPU ms |
|---|---|---:|---:|---:|
| TMbaseR3 | 480b29de | 62 | 32 | 11.26 / 10.94 |
| TMcarryR3 | fd1db6a4 | 77 | 48 | 10.00 / 9.72 |

Both passed an independent Python integer oracle for lengths 0..499 with seed 334. The suffix R3 is the harness key only. Neither uses the R middle-end. See the main study for T native timings. The E31 assembly control inlines the operation, so cannot isolate register allocation across calls.

## Replay

Run `python3 pilot.py` here for a rebuild and hash and pass comparison, or `./install.sh` to also stage both T controls for linking. The archive contains MIR snapshots, object hex with disassembly, exact commands, pass arguments, elapsed and child CPU seconds. Run `python3 measure.py` to summarize frozen public timings or append `--run` after rebuilding to repeat tests and timing on CPU 4. New outputs go to `.lake/e33/machine/`. The public archive includes graphs, constants, checks, raw rows and MIR metrics. Shared setup took 17:28:46–17:29:07. Packaging, driver adaptation, measurement, staging, coordination and write-up took 17:30:46–17:32:16, 17:32:33–17:34:30 and 17:34:36–17:35:20, including a dropped documentation command. Six seconds at 17:30:01–07 were between tasks.

## Conditional vertical trace on BHbaseR3

The [hand proposal](claim.json) and [checker](certificate.py) concern one conditional byte-vector effect in the new [Rust B base](../src/BHbase.rs), compiled through R and the ordinary O3 backend. This worker-specific check has **no credit in the common comparison**. Run `python3 certificate.py` after the main build of BHbaseR3 (Python capstone 5.0.7 and pyelftools 0.32). It independently regenerates input.bc, post.bc, leaf.o, 0.so and 32.so and requires exact agreement with the native study files. It checks each linked placement directly and matches the [saved receipt](certificate.json.gz) including proposal, source, contract, tools, data, code and checkpoint identities. Snapshots are observations of separate stop runs. Neither restart nor a metadata rebuild substitutes for the measured code.

**Claim.** At a valid query header assume the ABI input pointer in RDI, query pointer in RDX, index j in RAX and m in RCX, j < m. The endpoints are valid and the immutable buffers and image satisfy the registered premises. At each complete group starting at word i, immediately after work+0x6f the 32 bytes in YMM4 are the low-nibble popcounts of bytes at byte address RDI+8i, in order. The following arithmetic advances i by four and decreases the remaining word count by four. This is the effect at that program point. It says nothing about the aggregate result.

| Boundary | Lookup and binding | Recovery |
|---|---|---|
| Rust | words at x.add(i), low = words AND 15, shuffle(table,low) | Direct |
| R output | copyload.i through %5 and %6 to %_3.i34, %i.sroa.0.0 is the word PHI | First loss of source-level low name. Recover by matching load, bitcast, mask and intrinsic use. |
| After finalize-isel | Base %25, PHI %8, VR256 %67 → %70 → %72 with %69 mask and %71 table | Derive from operands. The high shift consumes the same load. |
| Before greedy | Cursor becomes %83, mutable across the loop | Recover by matching the copy from %3 and the +4 recurrence. Constants moved to the entry block. |
| After virtregrewriter | RDI + 8 R14. YMM4 successively contains data, index and answer. YMM0 and YMM1 are the constants. | Live intervals matter. A single register name cannot describe all three values. |
| Both ELF links | VMOVDQU at +0x60, VPAND +0x6b, VPSHUFB +0x6f. Addresses 0x3040 and 0x3050. | Reconstruct two 32-byte constants from 4- and 16-byte broadcasts. The two literal MIR loads did not survive. |

The checker recognizes fixed source, SSA and MIR expression templates. The decoded loop and cursor tests include both unsigned branches, actual data addresses, register aliases, all intervening instructions and the back edge. Given valid query state, shifting the u32 endpoints by six produces first and end, and subtracting them gives a remaining count in 0..8192. The checker enumerates those counts, checking the four-word guard, sufficient bytes, decrease and continuation. For each byte position and all 256 values it indexes the correct 128-bit half of the actual broadcast, checks the zero-bit rule and compares to integer popcount of the masked input. The read, comparison and register semantics are trusted templates. Capstone and pyelftools, compiler snapshot fidelity, the template-to-language interpretation and the induction tying query states together remain review obligations. The script does not verify Rust expansion, all LLVM semantics, arbitrary intervening transformations, query reachability from every preceding tail, or the full function. This trace adds no Lean theorem or independent review.

All 15 semantic negatives were rejected, including a changed remainder branch, stale assignment, incorrect byte lane, missing step, changed bound and damaged ELF constant. A changed caller assumption also invalidated the receipt. Consistent local virtual renaming and commuted VPAND encoding passed slice rechecks. The renaming control concerns the template, without compiling a renamed MIR file. A wrong scalar tail is outside this claim.

Elapsed development for this separate diagnostic was 17:34:30–36 inspection, 17:35:20–17:36:20 mapping and upstream recognition, 17:36:20–57 linked checking, 17:36:57–17:37:59 controls, binding and repeated replay. Missing Python z3 prompted direct finite enumeration. The archived run spent 108.4 ms rebuilding and capturing, 16.6 ms binding, 3.8 ms checking and 9.5 ms on controls. Hash equality was rechecked after full regeneration. These numbers include no independent review. Documentation and final checks took 17:37:59–17:38:49.
