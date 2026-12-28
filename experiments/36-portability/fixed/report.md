# 36.2 · Fixed two-word control

**Both ports passed all nine linked entry checks**, including the call from the C adapter to the polynomial worker. The checks cover both allowed destination layouts for addition. The same 10,000 requests per build passed on native AMD64 and emulated Arm64. The [native follow-up](../native/check.log) reproduced both Arm64 response hashes on hardware. The fixed control was not timed.

[Contract and ABI](contract.md) · [Tools](raw/tools.txt) · [Build identities](raw/build.txt) · [Tests](raw/tests.txt) · [Decoded slices](raw/decode.txt) · [Machine evidence](raw/checks.jsonl) · [Faults](raw/faults.jsonl)

## What transferred

[Experiment 35's final Rust](../../35-verified-low-level-evolution/library/A/caller/alias.rs) compiled unchanged for both targets. The [AMD64 assembly](../../35-verified-low-level-evolution/library/B/caller/alias.S) stayed unchanged. The [new Arm64 assembly](arm.S) reimplements eight leaves. It retains two words in registers, uses MUL and UMULH for the low product, two MADD instructions for the cross terms, then ADDS and ADC for the addend. Both Horner stages share that macro. Rust also lowers to these operations and interleaves the stages. The new assembly uses paired loads and branches on the output length for its conditional stores. Rust uses a pair store for two words and a test-bit branch on the one-word path. Neither generated helper calls nor a hidden result pointer were needed.

The shared [C adapter](../../35-verified-low-level-evolution/library/bench/adapter.c) receives the returned pair directly. Its private frame costs 32 bytes on both machines, including the internal return slot on AMD64 and the saved link register on Arm64. All eight leaves use zero stack. No allocation, target dispatch or tuning. The totals below sum ELF symbol sizes including the adapter, excluding inter-symbol padding, harness and runtime.

| Implementation | AMD64 bytes | Arm64 bytes | AMD64 checker wall / CPU s | Arm64 checker wall / CPU s |
|---|---:|---:|---:|---:|
| Rust | 470 | 508 | 0.994 / 0.996 | 1.162 / 1.164 |
| Assembly | 448 | 452 | 0.887 / 0.888 | 1.007 / 1.009 |

These are verification costs on the AMD64 host. The harness ELFs occupy 16,528 and 16,424 bytes on AMD64 and 71,664 and 71,376 bytes on Arm64 in the same order. Layout and runtime overhead dominate those file sizes. No emulated performance measurements were made.

## Assurance matrix

[Baseline reproduction](raw/baseline.txt) matched original source, worker object and executable hashes for final deliveries 6 and 7 at both placements. The inherited checker passed 36 routine checks there. We then relinked both implementations with the same [ABI harness](harness.c) as on Arm64. All evidence below concerns these four new links. Each cell gives the number of checked terminal paths, including any infeasible paths. Addition lists disjoint and exact alias separately.

| Entry | Replayed Lean theorem | AMD64 Rust | AMD64 assembly | Arm64 Rust | Arm64 assembly |
|---|---|---:|---:|---:|---:|
| vlen | len_spec | 1 | 1 | 1 | 1 |
| vcmp | cmp_spec | 1 | 1 | 1 | 1 |
| vadd | add_spec | 1 | 1 | 1 | 1 |
| vsub | sub_spec | 1 | 1 | 1 | 1 |
| vmul | mul_spec | 1 | 1 | 1 | 1 |
| vmadd | madd_spec | 1 | 1 | 1 | 1 |
| poly | poly_spec | 1 | 1 | 1 | 1 |
| client | client_spec | 6 | 6 | 6 | 6 |
| add_into | addInto_spec, alias_spec | 5 + 5 | 6 + 6 | 5 + 5 | 5 + 5 |

* **Tests for every row.** The [Python integer oracle](test.py) compares full responses for 2,000 edge and 8,000 seeded mixed-width requests, including all statuses, prefilled suffixes, the original inputs and in-place results. Both AMD64 builds ran natively. Both Arm64 builds ran under qemu-aarch64 emulating Cortex-A53 using the cross sysroot. Equal response digests accompany the comparison. Tests alone cannot exclude stores restoring an old value.
* **Mathematics.** The unchanged [Lean model](../../35-verified-low-level-evolution/library/model.md) checks its natural-number specification, lengths, carry, borrow, product decomposition, Horner law and final memory snapshots. The reviewed link to bit vectors interprets each 128-bit pair as low + 2^64 × high and reduction as truncation. Unsigned comparisons and high-then-low nonzero tests implement order and canonical length. The conditional store predicate selects precisely indices below the successful length. This interpretation is manual.
* **Implementation and correspondence.** The [AMD64 checker](../../35-verified-low-level-evolution/library/check.py) and [Arm64 checker](armcheck.py) symbolically execute the exact linked instructions under their ISA models. No separate Rust, assembly source or C source refinement proof. [ELF extraction](audit.py) checks unique symbols, non-overlapping executable file mappings and absence of overlapping relocations. [GNU objdump cross-check](decode.py) agrees with Capstone on bytes, boundaries and direct targets. Triton accepts all 521 static instructions including padding inside symbol bodies. No unsupported instructions, timeout or false acceptance was observed in these checks.
* **Paths and memory.** Each branch explores both outcomes. The checker verifies the decoded successor or return PC, saved registers, restored stack and exact output words under path constraints. Symbolic bases use disjoint representative allocations, with the first operand and destination unified for the alias case. Every effective address must equal its declared base plus a fixed offset. The Arm64 checker also validates pair access widths, stack initialisation, SP depth and X18 through X30 restoration. The Arm64 checker excludes worker stack access. Scalar forms leave preserved vector state untouched. The check assumes the nonwrapping, alignment and memory permissions in the contract.
* **Product reasoning.** As in Experiment 35, distinct limb products become arbitrary fresh words after matching operands in either order. Equality to the expected operands is discharged for each match. Arm64 also checks the Triton destination against the corresponding low product, high product or low product plus accumulator before substitution. The second Horner stage uses the first stage's symbolic result. The extension addresses UMULH and fused multiply-add, with no new ISA interpreter. In the [queries](raw/checks.jsonl) Arm64 result 0 means UNSAT. Result 1 during operand search rules out that proposed match and the checker must find another. Final symbolic failure queries require UNSAT. Constant predicates are evaluated directly. A solver timeout, unsupported operation, unmatched term or unfinished path refuses the entry. The per-query timeout is 1,500 ms.
* **Composition.** Both adapters make exactly one direct call for valid capacity, none for invalid capacity. Each call must resolve to the checked poly in the same ELF, pass the original p and establish the correct stack and return address. The caller uses a summary with arbitrary pair result and volatile clobbers. It must implement the prefix policy for every returned pair. The separately checked leaf provides the polynomial value, preserved state and absence of stores. The caller verdict depends on that leaf. The call instruction is executed symbolically and the callee body is checked separately.
* **Trust.** Trust the Lean kernel for the abstract model, Python drivers, Capstone, pyelftools, Triton semantics and embedded solver, the ABI interpretation, normal loader behaviour and CPU conformance. GNU disassembly provides a separate decoding check. There is no kernel proof of instruction semantics, toolchain, startup, loader, harness or the composition bridge. The bounded checks say nothing about induction on runtime lengths.

## Fault controls

[Predictions](raw/predictions.txt) preceded [injection](faults.py). We mutated each implementation on each target, relinked, refreshed object and executable hashes, and confirmed only the intended symbol changed among the nine. The checker reran on that symbol. The first disjoint failure sufficed to reject a bad addition. These are semantic refusals on new code, with no digest rejection. A harmless rebuild reassigned the temporary to another volatile register.

| Change | Observed in all four builds |
|---|---|
| add_into, ADC → ADD | SAT counterexample |
| add_into, invert capacity branch | SAT counterexample |
| add_into, store beyond the second word | Bounds failure |
| client, call vmul in place of poly | Direct target failure |
| vlen, use RBX or X19 without restoring | SAT saved-state counterexample |
| vlen, use RDX or X17 | Accepted |

## Cost and reproduction

One agent, 28 December 2026 UTC. Approximate elapsed intervals include tool waits. Activity within a combined interval was interleaved. The work inherited the original API, proofs, AMD64 checker, both original sources, installed cross tools and solver environment. Experiment 35's [original cost ledger](../../35-verified-low-level-evolution/replay.md) accounts for the earlier work. No fresh implementation trial or independent timing comparison is implied.

| UTC | Activity | Seconds |
|---|---|---:|
| 12:59:19–13:00:00 | Read contracts and verifier, inspect Rust cross-lowering, reproduce AMD64 and Lean | 41 |
| 13:00:00–13:00:50 | Probe machine support, write Arm64 assembly, common ABI harness and build | 50 |
| 13:00:50–13:01:11 | Independent oracle and first complete test | 21 |
| 13:01:11–13:02:26 | Inspect Triton flags and pair accesses, implement AAPCS64 paths, contracts and product checks | 75 |
| 13:02:26–13:02:52 | Common ELF audit driver and [first Arm64 application](raw/first.jsonl) | 26 |
| 13:02:52–13:03:54 | Predict, implement and run controls | 62 |
| 13:03:54–13:05:52 | Review, second decoder, packaging, record and repeat | 118 |
| 13:05:52–13:07:30 | Contract, reporting, review and handoff | 98 |
| **Total** | **Approximate elapsed agent cost** | **491** |

The initial AMD64 verification took 4.11 s wall, 3.70 user, 0.41 system across the four original links. [Recorded application](raw/effort.txt) on the four new links took 4.20 / 4.01 / 0.20 s and the control suite 2.01 / 1.81 / 0.19 s. Individual compiler and linker times in [the build log](raw/build.txt) use the same order, rounded to 10 ms. These subprocess times are included in the agent intervals. The first complete port and first machine checks passed. Tool setup from scratch and separate author costs for interleaved work are unknown.

Run `./replay.sh` here on the pinned AMD64 host with [Experiment 35's environment](../../35-verified-low-level-evolution/tools.md), the aarch64-unknown-linux-gnu Rust target, cross GCC, binutils, arm64 libc sysroot and qemu-user. The scripts use baseline target defaults, Rust -O with panic abort, GCC -O3 for the shared adapter and -O2 for the harness, non-PIE links and no feature overrides. The [repeat](raw/replay.txt) regenerated the identities, tests, code slices, verdicts and control outcomes. Fresh records go under ignored build/raw. The comparison excludes variable solver times, counterexample text and wall costs.
