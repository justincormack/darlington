# Experiment 24 — Resource guarantees and typed machine-oriented representations

**Completed.** See the [report](experiments/24-typed-low-level/report.md), [frozen protocol](experiments/24-typed-low-level/protocol.md) and [reproduction guide](experiments/24-typed-low-level/reproduce.md). The conditional typed representation stage stopped after testing the smaller caller-side check. The original plan follows.

**Can agents preserve a bound on retained storage or copying while optimising real executable code? Where does ordinary Lean need help from a lower-level representation?**

[Experiment 23](experiments/23-property-discovery/report.md) found a useful optimisation and a counterexample. Three run-length encoders estimated output capacity from a prefix. Against the same loops with a fixed reservation, they saved 5.5–19% in aggregate time. Moving nine singleton runs to the front of otherwise identical data increased retained capacity from 640–670 slots to 30,545 across five results. All three still returned exactly the right runs.

A second example shows the opposite danger. Keeping an unnecessary alias across a tentative compaction write caused quadratic copying. A retained snapshot legitimately required one copy. Insisting on exclusive access at every write would exclude a useful implementation.

Start with those two cases. The previous search produced **no live violations** of its copy or constructor limits. It established the cost of particular mistakes, but left the value of enforcing a rule unresolved. Test whether the failures recur under change, what it costs to rule them out and whether the guarantees reach executable code. Make the broader assembly comparison conditional on finding a concrete gap.

## 24.1 — Freeze two resource contracts

For the baseline reproductions keep the exact Lean functional theorems, native output and snapshot checks, and ordinary optimised implementations from Experiment 23. Use the [worked examples and proofs](experiments/23-property-discovery/reproduce.md) as common starting material. Require the same observable inputs, outputs and caller obligations across alternatives. State the supported sizes, machine arithmetic, allocation assumptions and ownership modes. Evaluate resource bounds in mathematical integers and check any machine-sized calculations for overflow.

### Primary case — Retained capacity after run-length encoding

Preserve the [ordered maximal runs and positive counts](experiments/23-property-discovery/runs/Spec.lean). Let `r` be the number of runs in the specification and `K` the physical capacity in element slots of the returned array while the caller holds it.

- Reproduce the [prefix reversal](experiments/23-property-discovery/stress.py) and the [matched reservation comparison](experiments/23-property-discovery/ablation.py). Keep the original five-result budget of `Σ K ≤ 3 Σ r + 160` for comparison.
- Test the stronger contract **`K ≤ 3r + 32` for every supported input**, regardless of order. Summing this bound over five calls implies the previous budget. The converse fails because the batch can hide an oversized individual result. The 32 slots allocate the old allowance equally. This is a new design choice. Include empty and tiny outputs where even a fixed reservation of 64 can fail.
- Compare the adaptive original, fixed reservation, and at least one plausible bounded design. Candidates include counting runs before allocating, growing from a small buffer, bounding speculative reservation by runs already observed, or compacting the result before return. Keep a fast valid alternative that uses a different strategy. Charge extra traversals, copying and allocation.
- Vary run lengths and transitions independently of the prefix. Include misleading prefixes in both directions, rotations that preserve the multiset of runs without merging neighbours, irregular mixtures, growth boundaries and unseen lengths. Exercise both unique and retained inputs. Reserve new generators and seeds beyond the published counterexample.

Measure output capacity at the caller boundary, including any backing buffer still retained by a view. Keep the returned representation fixed in the main comparison. Account separately for temporary buffers, payload objects, peak live storage and the cost of releasing results where measurable. A final shrink can pass the contract while increasing peak usage or runtime.

### Second case — Copy volume during stable compaction

Preserve the [stable filter and wrapping sum](experiments/23-property-discovery/compact/Spec.lean) and any caller-owned snapshot. Reproduce the [eager and delayed update pair](experiments/23-property-discovery/mechanism.py) at increasing lengths. At 2,048 input words the original probe charged 4,182,016 copied slots to the eager loop, zero to the delayed loop with unique input and 2,048 with a retained snapshot.

For an input of length `n`, test **`C ≤ n` per call**, where `C` sums live word slots duplicated to preserve existing array contents when detaching shared storage. Include explicit clones used for this purpose, copies of partial arrays and work in callees. One full snapshot copy is permitted. Requiring zero copies on unique input is a separate performance hypothesis.

Define the charged operations and their costs before grading. Record the earlier direct indexed-write proxy alongside the new count. Track growth, output construction, trimming and any copies shifted into caller preparation separately. A claim about total copying needs a bound that covers those operations too. Keep the same end-to-end caller when comparing moving a copy with eliminating it.

Exercise empty, all-kept, all-rejected, sparse, dense and clustered inputs. Vary the lifetime of a redundant alias, preserve an essential snapshot, and move an update across a module boundary. Include a valid fresh-output loop as well as the in-place implementation. Check that splitting one copy into several smaller ones cannot evade the volume bound.

## 24.2 — Establish what existing tools can guarantee

For each case, build the smallest useful comparison in the pinned Lean toolchain. Start with the [existing probe](experiments/23-property-discovery/probe.py), an independently checked functional theorem and ordinary native builds. Inspect how the pinned runtime implements reservation, growth, sharing and release. Identify which behaviours are documented contracts, which depend on this runtime revision and which remain assumptions.

| Evidence | Question to answer |
| --- | --- |
| Functional Lean theorem | Does this exact source compute the specified result on every input? |
| Sampled native check | Did this executable or its instrumented counterpart exceed the limit on these calls? |
| Resource theorem | Under which operation semantics and preconditions does every execution satisfy the bound? |
| Implementation correspondence | What connects each charged operation and cost in the theorem to the built program, including imported helpers? |

Try an ordinary Lean library or restricted interface before adding syntax. For example, expose a buffer with a capacity invariant or an update operation that accounts for a possible initial detach. Prove a bound on the actual implementation where possible. If capacity or alias state is absent from the source semantics, make it explicit in a small executable model. Derive the implementation from the model or give a checked correspondence argument where feasible. List each remaining assumption. Replaying matching traces can falsify a model and still leave its universal validity open.

Use positive and negative controls. Require exact output checks even for deliberately resource-invalid variants. Include a separately compiled helper that performs the work, a legitimate snapshot copy, an early oversized reservation and a bounded implementation with a different growth policy. Establish the expected outcome independently of the checker under test, using a worked trace or a separately instrumented runtime path. For each checker report true violations, false alarms, missed violations and unknowns. Record which program an instrumented build measures and whether instrumentation changes alias lifetimes or lowering. Treat uncovered operations as unknown for a guarantee. A zero counter alone is insufficient.

**Decision after this stage.** Publish a short record per property with the strongest supported claim, the cheapest adequate mechanism, counterexamples, trusted components and gaps. If a source library works, carry it into the agent comparison. If only a sampled check works, test its practical value and identify precisely what prevents a proof. Establish a credible path from any proposed stronger check to the executable before investing in a machine-oriented implementation.

## 24.3 — Can agents preserve the bound through change?

The primary outcome is a functionally verified delivery meeting the resource objective on independent evaluation within a fixed budget. Report separately how many deliveries have a checked universal bound and how far it reaches. A sampled pass earns no proof credit.

Start from a compliant implementation in each case. Use one substantive change per case. The proposed changes are subject to independent calibration.

- **Encoding.** Introduce a positive runtime limit on the count in one record. Split longer runs into full chunks followed by any nonempty remainder. Require the exact ordered records. Replace `r` in the bound with the specified number of emitted records. Include limits of one, exact multiples and a final singleton. This changes how well a prefix predicts the required storage.
- **Compaction.** Extract the update into a separately compiled helper and add a caller mode that returns the original snapshot for a later audit. Preserve the unique-input path for callers that skip the audit. Check the full snapshot after compaction and charge detaches across the helper boundary once. Test whether copying work disappears from the original probe while remaining in the executable.

Freeze the revised functional theorems and resource units before dispatch. Use known broken examples for checker controls and repair calibration. Count injected faults and newly introduced failures separately.

Give fresh agents the same worked implementation and proof, property statement, known counterexample, tests, training workloads and performance objective. Change only access to the additional check and its effect on delivery.

| Arm | During development | Delivery rule |
| --- | --- | --- |
| A · stated contract | Common tests and timing, with the resource rule explained | Common gate |
| B · diagnostic | A plus the chosen resource checker and actionable diagnostics | Common gate, may submit despite a warning |
| C · enforced | Identical checker and diagnostics to B | Common gate plus the resource check |

Choose one checker per case before scoring. State whether it enforces a sampled budget or a theorem. Require a positive check for C, recording unknowns and checker failures separately from confirmed violations. All arms must meet the same functional and safety requirements. Independently check all submissions offline, including safe candidates rejected in C. Record the best otherwise eligible result, voluntary repairs, abandoned approaches and time lost to false alarms. Compare A with B for feedback and B with C for enforcement. If a library changes the available operations, give all three arms the same interface or measure the interface change separately.

Calibrate on disjoint tasks. Freeze tasks, inputs, evaluator, packet identities, checker scope, host and compiler settings, deadline, checkpoints and nomination rules before launch. Plan three randomised complete blocks per case, **18 fresh sessions** for both cases. Use equal budgets including reading, builds and repairs. Preserve intermediate attempts. If calibration finds no plausible opportunity for a rule to affect a decision, report that limitation and redirect the case to the correspondence study. Do not manufacture evidence of recurrence by counting planted failures.

Use the [Experiment 23 measurement protocol](experiments/23-property-discovery/protocol.md) with the revised contracts. At each checkpoint nominate the fastest completed implementation on training data that passes the assigned delivery rule. The common gate requires the revised external Lean theorem on the measured source and native output and snapshot tests. Keep held-out data private until nominations are frozen.

Apply the same independent resource evaluation to all nominees, including A. Require a pass on every held-out call for the primary outcome. Report incomplete coverage separately and count it as unconfirmed. If the evaluator cannot distinguish the valid and violating controls, resolve that gap before scoring the case. Report individual sessions and within-block contrasts before pooling. Three repetitions give descriptive evidence only.

- Record time and distinct implementations to first qualifying delivery, completion rates, missed deadlines and verified runtime at fixed checkpoints. Charge misses the full budget. Keep the best tested and best verified choices separate.
- Measure against the fast unconstrained implementation and a compliant baseline on the same revised semantics. Show the runtime cost of the bound by workload, including adverse orders and both ownership modes. Use uninstrumented timed binaries, shuffled paired repetitions, warm-ups, multiple linked placements and sibling activity checks. Keep close rankings unresolved.
- Retain source, theorem and binary identities, linked code size, generated operations, capacity and copy counts. Charge initial modelling, checker construction, proofs, documentation and lowering separately from recurring inference, build, checking, execution and repair costs. Report actual cumulative cost across the changes, including work that did not pay off.

If no warning affects a choice, report the limited evidence about enforcement. If a gate improves compliance by preventing delivery, show that loss of coverage alongside the success rate.

## 24.4 — Conditional comparison with a typed machine-oriented representation

Proceed with **one** property only if the earlier stages identify a consequential failure that recurs or is costly to prevent, a specific shortcoming of ordinary source or its checks, and a plausible way to close it at a lower level. Distinguish a missing observation in the runtime from a missing language feature. If exposing one primitive or checking a linked operation suffices, test that first. Otherwise stop with the ordinary-source result and document what remains unresolved.

Reuse existing semantics and tools where possible. Relevant precedents include typed assembly languages and [Jasmin](https://jasmin-lang.readthedocs.io/en/stable/). A small Lean embedding may suffice. Model only the operations needed for the selected case, including ownership transitions or capacity changes, bounds, fixed-width arithmetic and calls. Keep semantics, checker and lowering inspectable. Demonstrate a rejected counterexample and acceptance of a valid alternative the simpler rule would exclude.

Compare the strongest ordinary source with a symbolic low-level implementation and the same implementation with the property mechanically enforced. Add unannotated assembly only if it helps isolate the value of symbolic structure. Hold the ABI, caller, representation boundary, allocator and functional obligations constant. Include conversion and wrapper costs. A raw buffer of a different layout or a changed ownership contract constitutes a separate intervention.

- First compare fixed implementations. Aim for identical instructions with checking enabled and disabled. Inspect actual linked code, calls and data movement. Account for any differences before crediting enforcement.
- Then repeat one held-out change with fresh agents, equal documentation, budgets and independent grading. Require edits in the assigned representation. Measure learning, verification, repair and generation costs. If the assurance levels differ, report the difference explicitly.
- Test whether an ordinary source change, a checked primitive, or an explicit lowering decision can reproduce the useful code after the change. Retain a transformation recipe only if it can be reapplied and checked. Avoid expanding into general compiler reconstruction.

An interpreted model alone cannot establish executable quality. Identify the target ISA and ABI, exact theorem, trusted runtime, compiler, assembler and linker assumptions, and any unchecked correspondence. Stop if the critical operation cannot be connected to the executable within the agreed feasibility budget. Freeze that budget before starting this stage.

## 24.5 — Deliverables and decision

Under `experiments/24-typed-low-level/` retain the contracts, baseline reproductions, control cases, proofs, checker and coverage records, stage decisions, frozen tasks, submissions, raw measurements, representative linked excerpts and reproduction instructions. Report aims, results and conclusions at each stage, including stages skipped and why.

Answer separately for capacity and copying.

1. Which expensive behaviours can be ruled out for all supported inputs, and which can only be detected on observed runs?
2. What assumptions connect a resource guarantee to the actual executable? Which helpers, runtime changes or caller edits can invalidate it?
3. How much performance does the bound cost, and does it move work or memory elsewhere?
4. Do fresh agents preserve it more reliably with diagnostics or enforcement? Which valid designs or deliveries are lost?
5. What is the smallest adequate mechanism, and what additional benefit, if any, justifies a typed low-level representation?

A useful outcome is a worked optimisation, its proof, a counterexample and a small external check. Recommend a stronger representation only where the evidence shows what it adds and what it costs.
