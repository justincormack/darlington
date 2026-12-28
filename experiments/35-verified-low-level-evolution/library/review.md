# Independent review of 35.4

**Verdict.** Both Rust and assembly baselines pass the reduced [API](api.md) on both placements, including the linked caller, under the machine assumptions below. I found no incorrect result, omitted exit or unaccounted memory effect in these four builds. This review covers the two baseline sources only. It grants no assurance to subsequent edits.

## Identity and replay

I checked the [manifest](bench/baseline.json) digests of both sources, both worker objects, all seven harness files and the four ELFs. All 28 symbol addresses and sizes matched. Each body lies in a file-backed read/execute load segment with no dynamic relocation into the body. Worker bytes match between placements per language. The 127-byte client at `0x401f60` matches across all four except the relative displacement at the direct call. I decoded that displacement from the ELF and compared the target with the worker symbol.

| Source | Placement | Target of call at 0x401f77 | Worker instructions / bytes | Worker paths | Client paths |
|---|---|---|---|---|---|
| A/base.rs | 0 | 0x402040 | 64 / 214 | 6 | 6 |
| A/base.rs | 32 | 0x402060 | 64 / 214 | 6 | 6 |
| B/base.S | 0 | 0x4020e0 | 61 / 203 | 6 | 6 |
| B/base.S | 32 | 0x402100 | 61 / 203 | 6 | 6 |

GNU objdump counts agree with [decoder evidence](evidence/decode). The worker counts exclude inter-symbol padding. The second decoder stops inside the caller. I inspected the caller separately with objdump. Replay from this directory used the [shared environment](../tools.md).

```sh
lean -DwarningAsError=true Library.lean
../../../.lake/e35env/bin/python -B check.py bench/build/{0,1}/bench{0,32}
../../../.lake/e35env/bin/python -B faults.py bench/build/1/bench0
```

Lean 4.37.1 passed. The only import is Std and the reported dependencies are within `propext`, `Classical.choice` and `Quot.sound`. I found no proof holes or additional axioms. The checker passed all 48 paths and rejected the four [mutations](evidence/faults). One timed replay took 0.65 s wall and 1.19 s CPU for Lean, 2.32 s wall and 2.32 s CPU for the linked checks. Reviewed SHA-256 digests follow.

```text
39b0a6e2853cc7dbe6ab3e283706c4db345b507a273909e2db651a84165195c3  Library.lean
c83b22e368c7bc0669f7a9f729878d2a62588e0e7fe1aef921287a877ba596c5  check.py
```

## What connects the evidence

* **M, proved.** In [Library.lean](Library.lean), two unsigned words denote low plus 2⁶⁴ times high. The canonical length predicate includes zero. Comparison is unsigned and subtraction adds the modulus before natural subtraction. The multiply-add law licenses reduction at each step. Starting with the leading coefficient is equivalent to the first step from zero. `poly_spec` and `client_spec` use the degree-two sum with a single final reduction. The fit test concerns this reduced value. The old output in `finish_spec` specifies final contents. Absence of transient output stores on errors requires separate instruction evidence.
* **S and B, mechanically checked under trust.** [check.py](check.py) compares the scalar workers to bit-vector specifications. For `poly` each stage shares fresh arbitrary product words between the expected expression and matching instructions. One can instantiate them in order with actual products because operand equality is checked before substitution, including the second stage's dependence on the first carry. In both disassemblies each stage uses one unsigned wide low-low multiply and two low-half cross products. Signed and unsigned products agree in the low 64 bits. No multiply flags feed a decision or carry. The later ADC in each pair consumes the preceding low ADD. This argument relies on the Python substitution rule, the radix interpretation and the manual correspondence to Lean.
* **Composition and totality.** Each worker is a straight-line leaf using just input loads and a return. At valid capacity the caller saves RBP and RBX, reserves eight more bytes, then calls with the unchanged input pointer and aligned stack. The new return slot is 32 bytes below entry RSP. The target returns to `0x401f7c`. The client check takes arbitrary result words and clobbers the relevant volatile registers. Instantiating those words with the separately checked target result is valid since neither the saved slots nor the input are modified. All direct paths return. The six client paths comprise invalid capacity before the call, two insufficient cases, and lengths zero, one and two. Only the last two write output. The 8-byte store uses RAX. Two MOVQ instructions and a register copy followed by PUNPCKLQDQ pack RAX then RDX for the 16-byte MOVUPS store.
* **Scope of trust.** I interpret the vector restriction as applying to the submitted workers. The supplied adapter requires baseline SSE2. Disjointness is from private frames and return slots, allowing buffers in older caller frames. Assume ordinary SysV entry with DF clear, valid return, mapped nonwrapping buffers, disjoint input and output and a conventional loader. Fixed-offset checks justify representative addresses here. The checker does not enforce every API instruction restriction, track every incoming vector register or model arbitrary fault conditions. These builds have no worker vector operations or reads of uninitialised vector lanes. New instruction forms, scratch layouts and alias patterns require renewed review. ELF parsing, Capstone, Triton semantics, its solver and the path driver remain trusted. No source refinement, compiler correctness, Lean proof of CPU execution or verification of the timing driver follows.

## Native evidence and measurement limits

I replayed the driver checks on all 18 reserve batches against each ELF with arguments `0 0`, skipping measured repetitions. All 72 invocations passed. I independently checked the packed oracle values with modular Horner arithmetic and verified the ordering and seeds of the 108 CSV observations against the shuffle. Regenerating the table reproduced its values. The padding labels are shifts, with opposite absolute alignments for the two sources. Both alignments support the reported tie.

One distinction matters for interpreting the capacity diagnostic. Across the nine distinct timed batches per regime, result counts for lengths 0, 1 and 2 were 0 / 27,648 / 9,216 initially and 0 / 4,608 / 32,256 after the shift. Thus **every timed capacity-zero reserve call returned 254**. Successful zero results occur in the untimed boundary checks, 60 per batch. The harness tests the zero case but supplies no separate throughput measurement for it.

Independent review cost on 28 December 2026 was 136.2 agent-seconds, 12:13:52.335379 to 12:16:08.542300 UTC, including replay and reporting.
