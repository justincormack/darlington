# Experiment 24 — Resource guarantees and typed machine-oriented representations

[Plan](../../experiment-24-typed-low-level.md)

## 24.1 — Can we reproduce the two failures?

**Aim.** Establish controls for testing stronger resource guarantees. Use the same Lean 4.37.1 sources, external functional proofs and native checks as [Experiment 23](../23-property-discovery/report.md). Rebuild the examples and repeat the trials on the original host. These are replications on the same inputs.

**Results.** The [matched comparison](data/matched.json) holds each run-length encoding loop fixed and changes its initial reservation to 64. Each ratio uses seven measured pairs after warm-up. Ranges span four placements. The last columns show total capacity across five outputs of 109 runs each in the [order test](data/stress.json.gz).

| Original loop | Adaptive / fixed time | Singletons last | Singletons first |
| --- | ---: | ---: | ---: |
| 1B | 0.811–0.915 | 640 | 30,545 |
| 2B | 0.822–0.941 | 670 | 30,545 |
| 3B | 0.807–0.923 | 650 | 30,545 |

The fixed controls used 650 slots in either order. The old budget is 1,795. Each prefix failure also violates the new individual bound of 359 slots, with 6,109 reserved. All six programs returned the right records. See the [raw timings and builds](data/ablation.json.gz).

The [compaction probe](data/mechanism.json) again measured the following live slots copied at nonexclusive indexed writes. The eager version keeps a reference in case the update is discarded. The delayed version decides first.

| Words | Eager, either ownership | Delayed, unique | Delayed, snapshot |
| ---: | ---: | ---: | ---: |
| 128 | 16,128 | 0 | 128 |
| 512 | 261,120 | 0 | 512 |
| 2,048 | 4,182,016 | 0 | 2,048 |

**Conclusion.** Keep the new per-call limits of three slots per specified run plus 32 and one input length of detaches. Both reject the intended examples without forbidding a legitimate snapshot. These measurements cover selected inputs and direct calls. Next check coverage across helpers and the runtime's actual growth policy.

## 24.2 — What can ordinary Lean guarantee?

**Aim.** Connect the two limits to the pinned runtime. Distinguish logical array equality from storage identity.

**Checked results.** [Bounds.lean](Bounds.lean) proves that no function on ordinary Lean arrays can recover the requested capacity of every empty reservation. Reservations of zero and 32 both denote the same empty array. A theorem over values alone loses this information. The file therefore gives an executable transition model and checks the following conditional results.

- Starting with at most 32 slots and consuming the accumulator exclusively after the first push bounds capacity by the maximum of the initial reservation and twice the number of pushed records. This implies the new bound. Reserving an exact count in advance also works under that ownership condition.
- For destructive operations on at most n live words with no newly saved aliases, an initial snapshot costs at most n copied words. A unique initial array costs zero. Consecutive aliases can break the bound.

**Connection to execution.** In the linked runtime, lean_array_push compares capacity with the live length for an exclusive buffer and **twice** that length for a shared buffer. It expands when capacity is at most that threshold. lean_copy_expand_array selects either the existing capacity or twice capacity plus two. It copies the live pointer slots. Header functions in lean/lean.h use lean_ensure_exclusive_array for indexed updates and pops, including pops inside an imported shrink. These observations concern this build, successful allocations and representable array sizes on x86-64. They are implementation assumptions in the theorems.

Sharing only the final push can even break the capacity bound. [Witness.lean](Witness.lean) builds 67 words starting at 32 slots, then returns both versions across one more push. The model predicts 270 slots for 68 results against a limit of 236. The native [control](data/controls.json) checks both sequences exactly and measures 270 slots and 67 copied words. The last push doubles a half-full buffer.

**Checker.** The [link probe](Meter.c) wraps the nonexclusive copy entry point and push, counts live slots once per detach and tests each observed push transition. The [caller](meter.py) samples the actual returned capacity. Growth volume can overlap detached volume. On all three original lengths the copy counts agree with the direct probe for both ownership modes. The empty-reservation design moves 1,004 live slots in nine growth events at length 2,048 with zero detached words. A cost model charging only detaches misses that work by design.

**Decision.** Use sampled checks for the agent trials. Ordinary Lean checks the functional theorem. The resource theorems cover traces satisfying the stated hypotheses. The compiler has no checked obligation to emit such a trace. Link wrapping can reach separately compiled calls, but misses internal calls, other primitives and manual reconstruction unless covered separately. Exercise the cross-module case before scoring. Treat unclassified copy strategies as unknown. There is no proof of native resource compliance from these tests.

## 24.3a — Do the checks survive an interface change?

**Aim.** Test the evaluator independently before exposing it to agents. The [encoder](runs/Spec.lean) now splits runs at a positive caller-supplied limit. The [compactor](compact/Spec.lean) must deliver a snapshot on request. Indexed writes go through a separately compiled store. Retain each of the [eight verified controls](examples.py), including unexpected successes.

**Results.** Each received 416 small calls and 68 training calls. The [per-call observations](data/boundary.json.gz) compare the link probe with the previous direct indexed-write counter.

| Implementation | Calls outside the limit, of 484 |
| --- | ---: |
| Encode from 32 slots | 0 |
| Adapt capacity from a prefix | 6 |
| Encode from 64 slots | 224 |
| Compute the exact record count before allocating | 0 |
| Update after deciding, test audit after work | 0 |
| Tentative update, test audit after work | 0 |
| Tentative update with explicit rollback choice | 342 |
| Update after deciding, test audit before work | 0 |

Two source formulations of the tentative update now behave differently. Lean moved the simple call to the non-inlined store inside the keep branch. The first two compaction controls have identical generated Solution C. An explicit choice between old and new arrays keeps an alias across each executed store. On a 1,752-word random half input with 867 retained words, this copied 1,518,984 slots. The earlier direct counter reads zero on every call for all four compaction controls, including all 342 violations. The link check sees the calls in the helper and in shrink.

A second change matters inside the allowed region. Constructing the result before looking at the audit flag inserts a reference increment even for callers who decline the snapshot. Branching first removes that increment on the unaudited path. The 1,752-word example falls from one full copy to zero there and still takes one copy with auditing. Both pass the limit. Keep this distinction in the performance results.

**Decision.** The controls establish an opportunity for a decision on both tasks, particularly the apparently modest reservation of 64. The compiler also avoids one of the proposed failures by itself. Score the common change starting from compliant code. Keep the deliberately broken controls out of the recurrence counts.

## 24.3b — Calibration and freeze

**Aim.** Exercise the proof, training and diagnostic path on two smaller changes, a fixed chunk cap of seven and a snapshot always returned.

**Results.** Both [pilot sessions](data/pilot/) found verified deliveries within 54 seconds, producing five successful submissions. Five earlier functional successes lost eligibility when Lean eliminated the unused runtime parameter and the caller probe failed to find the reduced-arity entry point. Both agents found ways to keep the parameter live. Accepting the reduced-arity symbol in the probe fixed all five [replays](data/retry.json.gz) without source edits. The remaining two attempts failed elaboration. No resource warning fired. The two pilot turns cost 173 summed seconds and 3,842 output tokens.

**Decision.** Use 150 seconds with a suggested finish by 135. Both changed tasks have working compliant and violating controls. The audit branch also distinguishes a free unique path from a needless but permitted copy. Run the [18 scheduled sessions](data/manifest.json) using the [frozen scoring rules](protocol.md). Rare violations may leave enforcement untested again.

## 24.3c — Independent evaluation and first block

**Aim.** Check the held-out evaluator against the deliberate faults before interpreting any search outcome. The [independent generator](exact.py) constructs every expected record and compacted word, the wrapping sum, snapshot tag and returned snapshot words. A diagnostic build [captures these fields](CheckOutput.c) for byte comparison after the resource sample. Ordinary binaries still use caller checksums outside the clock. Identical Solution and Spec objects feed the two links.

**Results.** All eight control implementations passed the exact comparison on 960 calls each. The adaptive encoder exceeded capacity on 40, the fixed-64 variant on 224 and the rollback compactor exceeded copying on 762. Neither 32 slots nor exact pre-counting failed. Both placements of the audit decision and the compiler-sunk simple tentative store passed. See [observations and identities](data/replay/) and [linked placements](data/placements/).

The first six sessions made 64 attempts. All 44 measured submissions included checked proofs. No live warning fired. Keep the second and third blocks unchanged. The evaluator records every successful attempt, including superseded ones. No search receives any output from it.

**Protocol note.** Before the first dispatch, the manifest comparison detected a Python tuple versus JSON list discrepancy in the workload dimensions. Normalising both via JSON changed only the launcher's recorded digest. No task, seed, packet or assignment changed.

## 24.3d — A new property from the revised semantics

**Aim.** Explain a recurring first-block choice without inferring a design rule from speed. All three nominated encoders base their initial request on the input length divided by the record limit. The old unbounded-run contract gave no such lower bound beyond one record for a nonempty input.

**Results.** [Reservation.lean](Reservation.lean) proves that every implementation satisfying the new functional theorem must return at least floor(n / limit) records. It follows by induction on the remaining input, accounting for the active run. The proof uses no distribution or ownership assumption. Consequently reserving 32 plus twice that quotient is within the budget. Given the exclusive push-chain hypothesis, later growth also stays inside it. All 44 measured first-block submissions passed the independent byte and resource checks.

**Decision.** Before timing, add two separately labelled investigator comparisons to the same verified encoder. In [follow.py](follow.py), runs5 changes the initial reservation alone using the lower bound. Runs4 keeps the previous prefix policy and [rebuilds](Repair.in) only if its request exceeds the budget for the actual result. The model checks both alternatives under the same ownership hypothesis. All 960 calls pass for each. On a misleading 4,096-word prefix case, rebuilding changes 4,096 retained slots to 51 with 102 pushes, compared with 66 slots and 51 pushes for the lower-bound policy. The original oversized array still existed during reconstruction. Exclude these exploratory alternatives from agent scores.

## 24.3e — Second block

**Aim.** Repeat the two maintenance tasks without carrying information from the first block into any agent packet.

**Results.** Six sessions made 46 attempts. All 39 measured submissions included proofs. They contributed 32 distinct workers when counted separately within each session, against 37 in block one. No measured submission exceeded either limit on reserve. All twelve sessions to date had a qualifying choice at 45 seconds. One second-block encoder used a ceiling division to reserve as much as three slots per guaranteed record plus the constant allowance. Another retained a fixed small buffer.

**Decision.** Preserve the last scheduled block. Separate the benefit of a problem-specific arithmetic bound from the effect of a diagnostic. Even if a proposed proof works, the cost of a live gate is difficult to justify from these first two blocks.
