# 35.2 · A composed, linked addition

**Aim.** Obtain full routine coverage for a bounded contract before committing to maintenance. [Contract](contract.md) · [Lean model and effort](model.md) · [Rust translation](../rust/report.md) · [Machine tools](../machine/report.md)

## What passed

The caller checks metadata, calls a three-limb carry chain and a four-word normaliser, checks output capacity and copies the canonical prefix. All possible 64-bit frame words are symbolic with the stated padding precondition. The normaliser is also checked with arbitrary four-word input. A2 and B use the same proof engine and **actual linked bytes**. The base and edit have these results.

| Build | Changed implementation | Addition / normaliser / entry leaves | Maximum entry steps | Symbolic check s |
|---|---|---:|---:|---:|
| [Rust base](rust-base.decode) | High-to-low tests | 1 / 4 / 25 | 74 | 1.09 |
| [Rust edit](rust-edited.decode) | Nonzero suffix counts | 1 / 1 / 7 | 78 | 0.74 |
| [Assembly base](asm-base.decode) | Carry into zero | 1 / 5 / 33 | 59 | 1.18 |
| [Assembly edit](asm-edited.decode) | Set byte and extend | 1 / 5 / 33 | 59 | 1.19 |

[Leaf records](paths.json) contain branch choices, path instruction count, symbolic obligation count, solver milliseconds and visited PCs. Counts include infeasible leaves. No case hit the 160-step refusal bound. The edit in Rust changed the number of paths considerably. The assembly edit changed the carry materialisation and displaced the next function. These are different edits, so replay costs do not establish a language ranking.

| Obligation | M · common | A1 · both Rust versions | A2 and B · both versions |
|---|---|---|---|
| Arithmetic and representation | Lean `run_correct` | Lean over trusted MIR extraction | Solver checked exact 256-bit sum, high nonzero length and output |
| Bounds and accesses | Logical indices | MIR subset and Rust validity assumptions | Effective addresses and access widths checked per path |
| Frame and errors | Value-level preservation | Result and output trace | Status, exact stores, preserved memory and saved registers |
| Return | Total Lean functions | Finite translated control flow | All successors covered, return target and RSP checked |
| Calling convention | Outside model | Trusted compiler and C boundary | Real internal argument registers, scratch, returns and SysV entry |
| Correspondence | None to native code alone | Same compilation emits MIR and object | Decoded executable symbol ranges used as symbolic input |

[Native checks](checks.json) passed 4,788 cases per binary, including 16 successes requiring all four output words, 602 capacity errors and 3,268 malformed requests. Separate guarded links checked both boundaries of a writable page, surrounding canaries, stack, direction flag and saved-register sentinels. These are supplemental T evidence. The guarded links have different addresses.

## Why the machine result holds, and what is trusted

[prove.py](prove.py) walks each non-PIE ELF with Capstone and symbolically interprets instructions with Triton. For each conditional it requires the next PC to be one of the two decoded successors and replays complementary path conditions from entry. Direct calls must reach the right helper, in order, with frame and scratch arguments established. The caller path executes through both callees, checks the scratch and length postconditions at their returns and retains the actual effects through the final return. The separate helper runs prove the addition and length contracts independently of caller control flow. The checker specialises to the observed register and stack layouts. A change to a spill or offset may need checker repair.

The proof uses symbolic pointer values and disjoint representatives for the frame and stack. Each concrete address must have the matching base plus fixed offset for every valuation on that path. Stack slots must be initialised before reading. The verifier tracks call/return stack addresses explicitly for implicit accesses. Inputs and the output suffix may not be written. Stack references must not escape in observable output, memory outside scratch or preserved state. Volatile registers can contain dead pointers under SysV. None of the admitted instructions changes DF. The reviewed binaries use no external data references or relocations in these routines.

The bit-vector interpretation is independently reviewable. Zero-extending two 192-bit inputs before adding in 256 bits precludes wrapping. Little-endian extraction of their four words implements the same radix decomposition as `Pilot.add_exact`. Padding equates the physical words to the logical prefixes. The maximum occupied index plus one is the same length as `Pilot.normalize_exact`. The conditional copy and status implement the remaining clauses of `Pilot.Spec`. This bridge is a reviewed interpretation, not a kernel-checked translation between the two logics.

Trust the ELF mapping and loader, CPU conformance, Triton semantics and solver, the Python driver and the interpretation above. The independent Lean decoder checks slice lengths and control-flow projections. It does not prove Triton's semantics or an equivalence with Kraken. The proof stops at the named routine entry and return. No claim covers startup, stdio, the external harness, arbitrary Rust or arbitrary x86. See [independent review](review.md).

## Faults, cost and decision

All [six refreshed mutants](tests.py) were rejected. The wrong call target failed the next-PC check. Displaced store failed the ordered-prefix check. Dropped carry, bad normalisation, RBX clobber and status change gave counterexamples. The initial RBX control also changed the value copied. The final control uses RBX for both load and store so the copied word stays correct. The final checker additionally checks exact output store order, internal stack restoration and input padding. An initial assembly link embedded the compiler's temporary object filename in the symbol table. Naming the object explicitly stabilised the digest. Rebuilding twice reproduced [the final identities](builds.txt). The decoder was rerun on these links.

The shared solver smoke and design began about 11:53 UTC. The B source and harness took approximately 11:55–11:56. Joint A2/B symbolic work, fault controls and guard checks ran about 11:56–12:00 UTC including repeated runs. Do not count this joint work twice. Separate costs are in the linked reports. Run `./verify.sh` here after [setup](../tools.md) and the decoder build, then run `../rust/verify.sh`. Rechecking replaces timing records.

**Decision.** Proceed under the stated machine-checking assumptions. This is a checked bounded implementation argument with independent model and byte evidence. The proof uses a trusted solver and a trusted correspondence driver. Its assurance differs from an end-to-end Lean theorem. Keep the B and A2 comparisons at this explicit boundary.
