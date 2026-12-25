# Experiment 24 — Resource guarantees and typed machine-oriented representations

[Plan](../../experiment-24-typed-low-level.md)

**The caller can determine whether a correct optimisation meets its storage bound.** All 18 maintenance sessions produced verified programs that passed the frozen resource checks. A follow-up changed only the input buffer's spare capacity. One finalist in the enforcement group returned an oversized result, even with a snapshot that forced copying. A small caller-side check preserved the fast path on ordinary inputs and used a verified fallback on oversized buffers.

Lean proved useful bounds on the number of records and the costs of modelled operations. No live diagnostic fired, so the advantage of enforcing the checks remains unresolved. The observed failure was repairable without a new typed low-level representation.

[Maintenance results](#243f--all-three-maintenance-blocks) · [Timing figure](timing.svg) · [Caller counterexample](#244--a-caller-can-violate-the-bound-without-changing-a-single-word) · [Reproduction](reproduce.md)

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

A second change matters even when both choices meet the bound. Constructing the result before looking at the audit flag inserts a reference increment even for callers who decline the snapshot. Branching first removes that increment on the unaudited path. The 1,752-word example falls from one full copy to zero there and still takes one copy with auditing. Both pass the limit. Keep this distinction in the performance results.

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

## 24.3f — All three maintenance blocks

**Aim.** Measure verified delivery, changes in search behaviour and the cost of live checks. Give all agents the bound, a compliant prior implementation and its proof, and an example failure. A has no live resource checker, B receives diagnostics, C must also pass those diagnostics to deliver. The primary outcome is compliance on independent evaluation within the deadline.

**Delivery.** The last six sessions made 49 attempts with 42 checked successes. Across the [18 sessions](data/sessions.csv) we observed 159 attempts, 34 elaboration failures and 125 measured submissions. All 125 included proofs. Independent rebuilding reproduced the generated Solution C, repeated the external Lean checks and matched exact native results on 960 calls per submission. There were 122 distinct measured source texts and 85 linked worker fingerprints after pooling. No packet files changed. Session isolation was procedural, with fresh CLI threads and working directories. The model service and caches were shared.

Every session had an independently qualifying delivery at the first 45-second checkpoint and at the 150-second deadline. All 84 measured B and C submissions passed live diagnostics. All 125 passed the frozen independent checks. There were no blocked alternatives, enforced repairs or lost deliveries. Every successful measurement included a proof, so the verified and tested checkpoint choices coincide. This leaves the effect of an actual warning or rejection unmeasured.

| Arm, six sessions each | Attempts | Measured | Distinct workers within sessions | Attempts / workers by 45 s | Diagnostic seconds | Output tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · stated contract | 53 | 41 | 35 | 12 / 10 | 0 | 21,374 |
| B · diagnostic | 54 | 42 | 35 | 13 / 8 | 25.88 | 20,038 |
| C · enforced | 52 | 42 | 35 | 15 / 10 | 25.76 | 20,109 |

The [effort ledger](data/effort.csv) records 2,390 summed session seconds, 265,563 uncached and 8,144,338 cached input tokens. Concurrent turns overlap. The [attempt ledger](data/attempts.csv) accounts for 103.0 s of elaboration, 84.6 s of proof checks, 107.5 s of harness and native builds, 2.9 s of native training and 51.6 s of resource checks. Failed attempts took 19.1 s including work in those categories. Diagnostics cost about 0.61 s per checked submission. The replay logged a further 337 summed worker seconds for the search submissions. Authoring, reasoning and repairs outside timed commands were not individually metered. Initial modelling, instrumentation and inspection were investigator work. There is no all-in cost estimate or measured payback.

**Runtime.** The [paired data](data/pairs.json.gz) contain 1,952 shuffled pairs over 25.3 s, including a warm-up round. Time only the call returning the required result. Input construction, final consumption and caller release are outside the clock. Each placement score takes the geometric mean of 16 class medians over seven measured pairs. Each session contributes the median over four placements. The references are the 32-slot encoder and compaction that branches on audit before starting work. Values below one are faster.

| Task and arm | 45 s | 90 s | 120 s | 150 s |
| --- | ---: | ---: | ---: | ---: |
| Encoding A | 1.000 | 0.704 | 0.697 | 0.745 |
| Encoding B | 1.003 | 0.693 | 0.693 | 0.693 |
| Encoding C | 1.001 | 0.810 | 0.799 | 0.799 |
| Compaction A | 0.639 | 0.402 | 0.395 | 0.395 |
| Compaction B | 0.649 | 0.403 | 0.406 | 0.402 |
| Compaction C | 0.642 | 0.402 | 0.401 | 0.401 |

Choices are frozen from training. The [individual checkpoints](data/points.csv) include reversals. Eight of 18 [within-block contrasts](data/contrasts.csv) changed order across placements. Only seven cleared the 5% margin at every matched placement. B beat C twice on encoding. No comparison resolved in the same direction in all three blocks. All measured finalist pairs survived the sibling activity check. With three repetitions and zero live violations, differences in the medians cannot identify a benefit from enforcement.

**Strategies.** All nine compaction finalists used fresh pushes, avoided detaches on the sample and handled a zero threshold specially. The zero-threshold class makes the aggregate particularly favourable. The bound permits redistribution of costs. One solution can reserve an input-sized output to avoid copies and still easily satisfy the copying objective. All final compaction workers were larger than the 798-byte reference. See [capacities, movement and linked sizes](data/candidates.csv). Size covers surviving Solution functions and omits imported code. The compaction call inventory showed push, the required store and shrink as the relevant mutation paths across the submitted workers. We found no alternative manual detach or unclassified bulk clone in their sources. Rebuilding the filtered result by pushing kept elements counts as output construction.

The [encoding certificates](data/certificates.json) instantiate the arithmetic proofs after scoring, with the actual definitions and theorem of each finalist. Seven use the quotient or rounded-up count to size a regular push loop, one retains a small fixed request and one repairs a prefix estimate by copying on overshoot. Checking these additional lemmas and their shared dependencies took 2.63 s after authoring. Each certificate describes a policy or branch under explicit premises. None proves that every lowered path implements its model. In particular, a result-length theorem for a one-record-per-word case says nothing about the backing array inherited from the caller.

## 24.3g — Does the measured advantage survive repeated calls?

**Aim.** Investigate a timing anomaly in the first workload class before interpreting the cost of a storage bound. Training and the primary reserve both warm up with a separate process. That leaves the first class of each timed process exposed to first-use effects.

**Method.** After scoring, [run the same caller three times](warm24.py) per process for all finalists and controls except the quadratic rollback loop. Compare identical inputs and unchanged worker instruction fingerprints across four placements. Of 108 links, 80 kept the same worker addresses and 28 shifted by 64 bytes. All retained the same offsets modulo 64. One of 700 measured pairs showed sibling activity. Keep the primary scores intact.

| Encoding control | Violations in 960 calls | Primary ratio | First pass in repeat | Third pass in repeat |
| --- | ---: | ---: | ---: | ---: |
| Start with 32 | 0 | 1.000 | 1.000 | 1.000 |
| Prefix estimate | 40 | 0.968 | 0.972 | 1.027 |
| Start with 64 | 224 | 0.874 | 0.879 | 0.995 |
| Count with list specification, then reserve | 0 | 4.368 | 4.419 | 5.336 |
| Prefix estimate with oversized result rebuilt | 0 | 0.989 | 0.992 | 1.045 |
| Reserve from guaranteed record count | 0 | 0.885 | 0.893 | 1.002 |

**Results.** In the [repeat comparison](data/warm.csv) with 64 slots, the 32-slot reference's first class fell from 91.7 to 11.5 µs between passes one and three. The 64-slot control went from 12.9 to 11.5 µs. Most of the apparent return on extra reservation disappeared. The design that pre-counts calls the list specification, so its cost does not rule out a cheaper counting pass.

The third-pass encoding medians for A, B and C were 0.777, 0.773 and 0.784. Compaction gave 0.381, 0.370 and 0.373. Testing the audit flag after starting work still cost about 9% over the branch-first implementation. The rollback control took 43.6 times the reference in the primary study and was omitted from this diagnostic.

**Conclusion.** The primary scores answer the fresh-process question. The repeated-call comparison weakens any case for choosing B on runtime grounds. It isolates sensitivity to process history without establishing an allocator or hardware cause. In subsequent experiments warm up inside the measured process and vary class order when investigating steady-state behaviour.

![Fresh-process and repeated-call ratios for all 18 finalists](timing.svg)

## 24.4 — A caller can violate the bound without changing a single word

**Aim.** Test the remaining assumption behind the singleton fast path. This investigation followed scoring and is separate from the primary comparison.

The third enforced encoder, [3C-runs, attempt 5](data/trials/3C-runs.json.gz), uses Array.map at limit one. It caches one pair for repeated values. The external theorem proves that the result has exactly n singleton records. The generated function containing singletonMap and mapMUnsafe updates the backing array with lean_array_uset. With a unique input this can reuse the original storage. With a snapshot, the first detach preserves capacity. In either case the number of records alone gives no upper bound on retained slots.

**Matched witness.** In [callers.py](callers.py) change just the input reservation to three times the input length plus 32, then plus 33. Keep the entire input sequence, seed, cap, ownership, worker and result unchanged. Run the 68 non-edge calls on the first reserve seed for **all 64 measured encoders**. Capture every output again.

| 4,096 singleton records | Input slots | Output slots | Detached words | Limit |
| --- | ---: | ---: | ---: | ---: |
| Unique, at boundary | 12,320 | 12,320 | 0 | 12,320 |
| Unique, one more slot | 12,321 | 12,321 | 0 | 12,320 |
| Retained, at boundary | 12,320 | 12,320 | 4,096 | 12,320 |
| Retained, one more slot | 12,321 | 12,321 | 4,096 | 12,320 |

The [extra slot](data/callers.json.gz) broke four calls in each of 3C-runs attempts 4, 5 and 6, including the finalist. They are descendants in **one session**, not three independent discoveries. No other encoder failed this test. The original live and reserve callers allocated exactly the input length. They never exercised this dimension. The counterexample refutes universal compliance for this finalist. It leaves the 18 successful deliveries under the frozen sampled objective unchanged. It also shows why inferring an unconditional resource guarantee from the checked arithmetic would be wrong.

**Two source repairs.** Route all calls through the already verified general loop, or retain the singleton shortcut but fill fresh exact-sized storage using Array.ofFn. Both [repairs](repair24.py) pass the external functional theorem, original reserve and the two new caller cases. Both return 4,096 slots on this witness. Their third-pass aggregate times on the ordinary caller are 1.079 and 1.166 times the original finalist respectively. The special case can be worthwhile. See [timings](data/repair.csv).

**One observation at the boundary.** [Guard.c](Guard.c) reads the caller's array capacity before consuming it. If it exceeds three times the input size plus 32, dispatch to the existing general path. Otherwise keep the finalist. This comparison is safe from arithmetic overflow for a physically representable array of pointers on the pinned 64-bit runtime. Both branches receive ownership once. [Guard.lean](Guard.lean) checks functional correctness of either choice and the missing capacity premise for inheritance at limit one. The adapter keeps the observation outside ordinary Lean equality. Its ABI, capacity access, dispatch and the relationship of the two lowered paths to their resource models remain trusted.

**Results.** The adapter passed all 2,880 calls in the ordinary, boundary and extra-slot suites. Edge inputs stay unchanged. With ordinary inputs its median third-pass time was 1.002 times the original, with a range of 0.994–1.004 across matched placements. With oversized inputs it cost 1.086 times the original, which fails on that workload. Compared with always using the general loop there, it measured 1.022 with a range of 0.957–1.056. The [guard comparison](data/guard.csv) used a fresh matched run. The archived caller stress, two repairs and guard runs took 14.3, 8.7 and 6.4 seconds respectively, including their local builds. All these ratios include the dispatch. There is no universal performance claim.

## 24.5 — Decision

**Keep the source, the caller contract and the boundary tests.** For compaction, ordinary Lean can separate the audit decision from the destructive traversal or use a fresh output. A link probe identified the deliberately retained alias even when moving work out of a module defeated the earlier counter. The agent comparison did not show a recurring copying failure that needed stronger enforcement.

For encoding, the revised functional requirement supplied a useful lower bound on output length. It supports safe reservation policies, subject to the push and ownership assumptions. Reusing a caller's buffer adds an independent premise about its original capacity. When a producer can establish that premise, retain it with the call site. Otherwise use fresh construction or check at the boundary if the measured benefit warrants the dependency on the runtime. Exercise at least one over-reserved producer in future tests.

**Stop before building a typed machine-oriented representation.** The one newly observed failure has an ordinary source repair and a small, effective runtime check. A scalar capacity observation closes the demonstrated gap for the tested callers. A new language would still need a sound connection to allocation, ownership and lowering. No current comparison establishes the benefit of paying for that connection in a new representation. Accordingly the conditional assembly, typed implementation and follow-on agent arms were skipped.

**Limits.** These results concern one host, one compiler, small synthetic distributions and three sessions per condition. The original evaluator did not vary spare capacity. The post-study caller change and its repairs were informed by inspection. No claim is made about arbitrary heap activity, peak resident memory, deallocation latency, unchecked runtimes or the population frequency of either mistake. There is no end-to-end verification of machine code. A useful next test would vary which caller properties are known at construction time and compare passing that evidence through interfaces with recovering it dynamically.
