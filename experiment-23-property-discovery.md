# Experiment 23 — Property discovery and constraint-guided optimisation

**Completed.** See the [report](experiments/23-property-discovery/report.md), [frozen protocol](experiments/23-property-discovery/protocol.md) and [reproduction guide](experiments/23-property-discovery/reproduce.md). The original plan follows.

## Question

**Can fresh agents use a few properties discovered during one optimisation search to find faster verified implementations of related computations in fewer trials? When does enforcing those properties help?**

[Experiment 22](experiments/22-verified-optimisation-search/report.md) recorded 704 measured submissions and 459 distinct linked fingerprints across compaction and FIFO. The family workflow explored 2.66 times as many distinct verified workers as individual verification. The largest compaction gains came from combining two algorithms, a choice that much of the search missed. All twelve final compaction choices retained about twenty times the reference array capacity on sparse inputs.

Use this evidence to investigate three separate claims.

1. Agents can discover properties that explain important performance differences and predict failures in unseen implementations.
2. Those properties guide search on other computations more effectively than historical measurements or a previous winner.
3. Mechanical feedback or enforcement adds value beyond stating the same properties as advice.

Test one further hypothesis explicitly. Knowledge of how to avoid expensive mistakes may transfer more readily than a prescription for achieving high performance.

## 23.1 — Discover candidate properties

Use the [archived compaction submissions](experiments/22-verified-optimisation-search/study.md) as the initial discovery corpus. Include fast, slow, speculative, failed and apparently redundant designs. Cover fresh and reused storage, fused and separate traversals, loop specialisation and adaptive selection. Add experiments only for missing contrasts.

Split by implementation ancestry before discovery. Keep close relatives and repeated workers together. Reserve entire design groups for validation. Record the split, any uncertain ancestry and the coverage of the resulting sets. Historical measurements are available for discovery. Collect fresh validation timings. Reserve the new computations for the transfer study.

Give independent discovery agents different overlapping samples of source, generated code, timings, workload descriptions and resource measurements. Withhold the published conclusions, the examples below, other agents' proposals and the transfer tasks. Ask them to identify structural differences, formulate a small number of predictions and propose ways to disprove them. Freeze their predictions before revealing the validation groups.

Investigators can test whether writers need exclusive ownership, copying work must be bounded or per-element allocation matters. Other candidates include bounds on retained capacity, machine-sized indexing, elimination of indirect calls and independent accumulators. Predicate predictability may determine when a traversal benefits from specialisation. Label investigator suggestions separately from independently discovered properties.

For each candidate retain a short record of the precise claim, scope, mechanism, predicted effect, positive and negative examples, possible check, falsification test and discovery cost. Record independent rediscovery, misses and redundant formulations. Prefer a small set that explains different failures.

## 23.2 — Test mechanisms and limits

Test the frozen predictions on unseen design groups. Record how often a violation predicted a slowdown, how many slow implementations the rule missed and whether the prediction held under different workloads. Compare with the frequency of slowdowns in the group as a whole. Where possible, construct matched variants that change one suspected cause. Keep the external contract, caller obligations, workload and compilation settings fixed. Verify equivalent results, inspect the linked code and measure the predicted intermediate effect as well as runtime. Record confounding changes and unresolved associations.

For example, in [Experiment 22's copy probe](experiments/22-verified-optimisation-search/data/copies.csv) one implementation reached the copy path on all 311,942 writes. Another reached it on 400 of 312,848 writes. Isolate the lifetime of the original array across a tentative write. Vary length and snapshot retention. Compare several formulations of the lesson.

- Avoid retaining an unnecessary alias across a destructive update.
- Require exclusive access at every write.
- Bound full-array copies per invocation independently of the number of writes.
- Bound total copied elements by a linear function of input length.

A legitimate initial copy for a retained snapshot can distinguish these claims. A count of full copies can miss repeated partial copying. Test for fast violations and slow conforming implementations. Measure whether each rule would exclude useful alternatives.

Choose at most three properties for transfer using the strength of the intervention evidence, cost of violations and feasibility of testing them. Publish the selection rationale, discarded claims and unresolved cases. Freeze the general statements and checks before adapting any interface to the held-out tasks. Keep the transfer results unavailable during selection.

## 23.3 — Compare what is retained

Give all search agents a common packet containing the functional specification, plain executable Lean implementation, ordinary tests, proof gate, compiler settings, workload description, objectives and training command. Supply only the assigned addition. The information arms are independent except for the deliberate E–F comparison.

| Arm | Additional information or facility | Comparison |
| --- | --- | --- |
| A | None | Fresh search |
| B | One previous verified compaction winner with its proof | Direct reuse and adaptation |
| C | Historical measurement table with anonymised structural features and workload classes | Discover patterns from data |
| D | Concise explanations of performance mechanisms and counterexamples | Generate strategies from causes |
| E | Precise property statements, scope and applicability conditions as advice | Guide search with explicit rules |
| F1 | E plus a checker that reports violations and permits submission | Value of diagnostic feedback |
| F2 | Same statements, checker and diagnostics as F1, with violations blocking delivery | Additional value or harm of enforcement |
| G, optional | Combined evidence and tools | Complementarity if resources permit |

Use a fixed historical selection rule for B and a common discovery corpus for B–F. Only B and the optional combined arm receive winning code. Exclude reconstructable recipes, identifying names, proof scripts and solution pseudocode from C–F. Keep checker interfaces free of solution hints. Give D and E comparable reading budgets. Freeze and review each packet for inadvertent disclosure before dispatch. Record actual packet sizes and reading costs, including the cost of querying a dense table.

For the negative-knowledge hypothesis, add a focused comparison on one transfer task. In separate sessions, give agents variants of E describing failure conditions to avoid or positive design choices to pursue. Match the mechanism, specificity and evidence as closely as possible. Score both failure avoidance and final performance. Look for recurrence of the original failure as well as discovery of a different successful algorithm. If only wording differs, interpret the result as a framing effect.

## 23.4 — Hold out related computations

Use three tasks with ordinary Lean source and a common word representation where practical. Establish an independent reference, executable oracle and external correctness theorem for each.

| Task | Contract and variation | What it tests |
| --- | --- | --- |
| Changed compaction | Preserve stable order and wrapping sum. Shift lengths, selectivity, clustering and snapshot frequency. | Reuse under workload change |
| Stable partition | Return both sides of a runtime predicate in input order, including duplicates. Vary imbalance and clustering. | Transfer to two competing output stores |
| Run-length encoding | Return maximal adjacent runs as value and positive count pairs. Preserve the exact input on expansion. Vary run lengths and transitions. | Transfer to cross-iteration state and variable output size |

Include empty, short and boundary cases, highly skewed data and unique and retained inputs. Keep the caller's observations identical across arms. Protect unseen evaluation inputs and task-specific solutions. Give each fresh session just one task. The two new computations provide the primary transfer evidence. A gain on changed compaction alone establishes only reuse.

Include an adverse condition. For example, keep many sparse outputs live under a published storage budget so that maximum reservation can become expensive. Freeze the storage metric and threshold during independent calibration. Give all arms the same objective. Measure speed and retained capacity separately, including cases where an agent correctly abandons earlier advice. Keep peak memory distinct from retained slots.

## 23.5 — Separate advice, checking and enforcement

Start with the cheapest adequate mechanism in the existing toolchain. Specify exactly what each check establishes and how it applies to the submitted program.

| Evidence | Example | Scope |
| --- | --- | --- |
| Theorem or checked resource model | Valid cursor range, preserved unread suffix, bound on modelled copying work | All inputs under the stated semantics and preconditions |
| Implementation check | Ownership discipline in a restricted interface, absence of an indirect call in a linked loop | Checked interface or identified executable region |
| Dynamic observation | Copy-path entries, allocation counts, output capacity, predicate distribution | Exercised builds and inputs |

Use known violations, boundary cases and valid unconventional implementations to test each checker. Record false alarms, missed violations and unknown results. Define how F2 treats unknowns before launch. Require equivalent checks and diagnostics in F1 and F2. Keep probes out of timed binaries and record their relationship to the executable. A source proof about a resource model requires separate evidence connecting the model to actual runtime behaviour.

Keep the common correctness and safety gate mandatory throughout. Only additional optimisation constraints vary. Apply the same resource checks offline to all arms without revealing results during search. Where safe and functionally correct, independently measure candidates blocked by F2. Record lost opportunities and distinguish a checker rejecting a candidate from that candidate failing the common objective. Report compliant delivery and the best otherwise eligible result separately. A sampled limit can enforce a benchmark budget, with no claim of a universal guarantee.

## 23.6 — Measure search and cumulative cost

Reuse [Experiment 22's protocol](experiments/22-verified-optimisation-search/protocol.md) as a starting point. Pilot task difficulty and checker overhead separately. Before dispatch freeze tasks, packet identities, budgets, training and reserve distributions, objectives, nomination rules, toolchain, placements, exclusions and treatment of misses. Plan three randomised complete blocks of A–F2 on each task for 63 independent searches. If no property can be checked credibly, run A–E and document the missing capability. Budget the focused negative-knowledge comparison separately. Prioritise repeated core comparisons over G.

Use fresh isolated sessions with equal resources. Charge time from task reveal, including reading, checker use, repairs and failed trials. Allow the same search strategies and proof timing choices in all arms. Preserve candidate ancestry, source, proof and binary identities. Audit information leakage and deviations. The session is the unit of replication.

- Plot best tested and verified quality against elapsed time and distinct measured workers. Freeze nominations from training results at each checkpoint. Credit a proof only after it passes on the measured source.
- Measure elapsed time and distinct trials at the first checkpoint where a verified nomination meets the frozen runtime and storage objectives on reserve. Include misses, rejected proposals, failed builds and duplicate workers so early pruning cannot manufacture a saving.
- Use paired shuffled native measurements, warm-ups and multiple placements. Report class ratios, regressions, uncertainty, capacity, copying, allocation and code size. Keep close rankings unresolved.
- Record known failures rediscovered, useful alternatives excluded and decisions to override advice. Compare E with A–D, F1 with E and F2 with F1 within task and block. Report individual outcomes before pooling.
- Record inference, authoring, compilation, proof, checking, repair and measurement costs separately. Charge original evidence collection, discovery, validation, packaging, checker construction and task adaptation. Distinguish existing archive reuse from rebuilding the evidence. Show cumulative costs over the actual tasks and identify unmetered historical work. Avoid assuming future reuse to recover setup costs.

## 23.7 — Decide what warrants representation support

Retain the corpus split, discovery records, interventions, rejected hypotheses, frozen packets, checkers and controls, session archives, proofs, scripts, raw measurements and report under `experiments/23-property-discovery/`.

For each property, report the measured consequence, successful and failed transfers, difficulty of preserving it, cost of advice and enforcement, valid alternatives excluded, existing language support and recommended treatment. Distinguish a useful explanation, an optional warning, an enforceable contract and a possible missing language feature.

Use this evidence to choose the scope of [Experiment 24](experiment-24-typed-low-level.md). Prioritise properties that matter repeatedly, are difficult to preserve and benefit from enforcement. If ordinary source, advice or an external check suffices, retain that simpler solution. Finding no case for a new representation is a useful result.
