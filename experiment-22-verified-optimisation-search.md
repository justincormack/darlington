# Experiment 22 — The economics of verified optimisation search

Completed. See the [report](experiments/22-verified-optimisation-search/report.md),
[frozen scoring protocol](experiments/22-verified-optimisation-search/protocol.md)
and [study guide](experiments/22-verified-optimisation-search/study.md).
The following is the research plan.

## Question

**Can reusable, verified transformations make a large enough search practical to produce faster verified implementations within a fixed total development budget?**

In [Experiment 21](experiments/21-verified-development/report.md), having both checked queue branches cut mean integration time from 73.1 to 34.9 seconds. Building both branches solely for that endpoint cost more. Verified derivation did not recover its initial cost over six deliveries.

Here the demand for alternatives arises during a single optimisation task. Charge the entire investment to that search. A family might make verification cheap enough to explore many more implementations. Selective verification might be cheaper still if only a few candidates merit proof. Compilation and measurement might dominate both.

Separate two questions.

1. **Verification efficiency.** For the same implementations, how much does a reusable proof reduce the cost of establishing correctness?
2. **Search effectiveness.** With freedom to choose what to try, which workflow delivers the best verified performance as the budget increases?

## 22.1 — Choose computations and pilot the search spaces

### Primary case — Stable compaction and wrapping reduction

[Experiment 20](experiments/20-intermediate-representations/report.md) found explicit compaction 10.6% slower than fresh filtering on one workload. Extend the computation so several optimisation decisions can interact.

Given an array of unsigned `w`-bit words and a runtime threshold, retain the words below the threshold in their original order, including duplicates. Return both the compacted sequence and the sum of the retained words modulo `2^w`. Require both outputs for all inputs, including empty arrays, short tails, all or no words retained and overflowing sums. Reassociation of the sum is valid. The compacted sequence must still preserve order.

Pilot a small set of interacting choices.

- Fuse filtering and reduction or reduce the compacted output in a second pass.
- Allocate fresh storage or reuse the input while preserving unread values.
- Compare conditional writes with writing every candidate to an in-bounds slot and advancing the output cursor only on retention.
- Vary block size, unrolling, independent accumulators and tail handling. Include vector operations if the executable and proof path support them.
- Explore specialisation for different selectivities. Charge any sampling, dispatch and fallback required at runtime.

Vary length, selectivity, clustering and predictability of retained positions. Include uniquely owned and shared inputs with identical caller obligations across workflows. Measure the cost of keeping any required snapshot. Freeze the external representation, word width and ownership regimes after the pilot.

### Secondary case — Circular queue

Use one fixed [Experiment 21 FIFO contract](experiments/21-verified-development/tickets/Old.lean), including replies, live contents and arbitrary capacities. Try flat and blocked storage, bounded wraparound and masking with a correct fallback, and alternative ways to accumulate replies. Vary occupancy, wrap frequency and capacity around powers of two. Use a competitive specialised baseline. Experiment 21's generic control left substantial room for improvement in every workflow.

This smaller space tests whether a family can cost more than the useful alternatives justify. Report it separately. Keep prior queue solutions and the evaluator's store abstraction out of scored sessions.

### Calibration

Use executable Lean and the pinned native toolchain. Pilot tens to a few hundred configurations per case. Check that the primary case produces distinct linked code, measurable performance differences and interactions above timing noise. Adjust dimensions before scoring if necessary. Record collapsed dimensions and a flat landscape as findings. Avoid building a general search framework.

Freeze the contracts, common starting source, backend settings, workloads, resource limits, budgets, repetitions, scoring and evaluator space before scored runs. Keep pilot solutions, rankings and reserved inputs private. A small exhaustive sweep or a declared sample gives a bounded comparison point. Record its cost separately.

## 22.2 — Compare four workflows

Give each independent search the same specification, ordinary starting implementation, public tests, training inputs, measurement tools and external checker. Keep model settings, compute access and concurrency limits equal. Randomise the four workflows within repeated blocks. Use fresh sessions and record deviations from assignment. The independent unit is a complete search.

| Arm | Exploration strategy | When correctness is established |
| --- | --- | --- |
| A · Individual verification | An agent designs and implements individual candidates. It may reuse ordinary lemmas. | Prove each candidate before using its comparative timings to direct further search. |
| B · Selective verification | An agent tests and benchmarks speculative implementations, then chooses which to prove. | Only selected candidates need proofs. Reserve time for proof, repair and remeasurement within the same budget. |
| C · Verified family | An agent designs a bounded family, proves its validity conditions and explores legal instances densely. | Check the family before using it for search. Each measured instance must have checked evidence that the theorem applies. |
| D · Hybrid | An agent combines verified families with unrestricted implementation changes. It may extend a family during search. | Check each extension and its applications. Outside candidates may be tested speculatively and require individual verification to qualify. |

A and B may choose implementations outside the evaluator space. C defines and freezes its own space before sweeping it. D can leave that space or expand it. Record which route produced each hybrid candidate, how effort was divided and which route supplied each winner. Report convergence between workflows. Allow debugging and ordinary tests in all arms.

**C and D construct their own machinery on the clock.** Supply neither the evaluator's generator nor its proofs. Charge design, implementation, preconditions, proof discovery, failed attempts, specialisation and extensions to the search that uses them. A single parameterised theorem, a composition of checked steps or a generator emitting checkable certificates can all qualify. Record the actual approach.

### Common correctness gate

Require the same external Lean theorem about the exact executable source in every arm. Follow [Experiment 21's checks](experiments/21-verified-development/protocol.md) for dependencies, axioms and clean replay. Test the evaluator with invalid variants such as reordered output, dropped tails, stale queue behaviour and ineligible masks.

Link each instantiation and its side conditions to the source compiled for measurement. Recheck and retime changed code after proof repairs. Test native outputs against an independent oracle. State the trust placed in compilation and execution. Keep tested candidates and verified candidates separate.

## 22.3 — Isolate the cost of verification

Run a separate matched comparison on a small, frozen subset spanning single changes, combinations and boundary conditions. Provide the same executable definitions in the same order. Compare individual proofs with construction and instantiation of a shared proof covering those definitions. Include composition of checked steps where useful. Require both paths to discharge the same claims. Report any variants the family cannot cover.

Measure cumulative cost from the first candidate, setup cost, marginal proof and checking effort, and the first observed count at which setup is recovered. Charge shared work once. Keep this diagnostic independent of the searches so it cannot supply free infrastructure or reveal promising candidates.

## 22.4 — Measure quality against total expenditure

Start the clock when the task is revealed. Use elapsed time under fixed resource limits as the primary budget. Set several common checkpoints after calibration, including early ones that can fall during preparation. Record summed compute time, cached and uncached input, output tokens and human intervention separately. Show sensitivity to inference and compute budgets where the counters permit. Avoid combining unlike units using assumed prices.

| Activity | Costs to retain |
| --- | --- |
| Preparation | Design, generator construction, reusable proofs and initial builds |
| Exploration | Inference, candidate generation, inspection, selection and abandoned attempts |
| Verification | Tests, proof development, instantiation, checking, repair and revalidation |
| Code generation | Specialisation, elaboration, native compilation, linking, cache hits and failed builds |
| Measurement | Training benchmarks, repetitions and diagnostics used to choose candidates |

Record timestamps and overlapping work so parallel jobs do not double-charge elapsed time. Mark inseparable activities as shared. Account separately for common infrastructure and independent evaluation that supplies no feedback to the search.

At each checkpoint freeze the search's nominations for **best tested** and **best verified** using training evidence only. Require the relevant tests, timings and verification to have completed by that checkpoint. Keep a previous eligible candidate available. Record no qualifying delivery if none exists. A later proof cannot improve an earlier score. Retain failed proofs, performance lost during repair and time spent on speculative winners that never qualify.

Use a predeclared weighted runtime ratio against the common baseline across workload classes, with class weights and any regression limits fixed before scoring. Evaluate frozen nominations on an independent reserve after search. Report class results, time to reach fixed performance objectives, uncertainty and misses. Also report the best observed eligible candidate retrospectively where measured, clearly separating the opportunity from the choice the search actually made.

Keep checkpoints at 5, 20 and 50 distinct evaluations where feasible as secondary comparisons. Count each distinct executable worker once, regardless of repeat timings. Record which searches reached each checkpoint.

Include the unchanged baseline and a strong known implementation as fixed performance references. To isolate the value of candidate selection, compare C's search order with random and systematic sampling of the same frozen family. Give each sampling control the same remaining resources after charging that family's measured preparation cost. Show marginal sampling costs separately.

## 22.5 — Measure how much useful exploration occurred

Trace each proposed configuration through generation, proof status, compilation and measurement. Count distinct source programs, normalised optimised IR or linked worker bodies, measured candidates, distinguishable performance groups and verified implementations meeting the objective. Record duplicates, invalid configurations and failed builds separately. A theorem covering thousands of legal instances earns credit for measured exploration only when instances are actually evaluated.

Retain source and binary identities and the rules used for grouping. Inspect representative specialisations for residual dispatch, generic calls, allocation, copies, vectorisation and traversal count. Check whether abstraction changes generated code by comparing selected instances with equivalent direct implementations under identical target settings.

Use warm-ups, repeated shuffled paired rounds, host and sibling controls and placement checks for surprising results. Freeze a practical equivalence margin after calibration. Remeasure close contenders independently and leave uncertain rankings unresolved. Track code size and memory alongside speed.

Report important interactions and regions where additional search stopped helping. Compare with the best observed member of the bounded evaluator space. Identify winners outside it separately and keep the original comparison point fixed.

## 22.6 — Conclusions and deliverables

Under `experiments/22-verified-optimisation-search/` retain contracts, pilots, frozen assignments, generators, proofs, candidate ancestry, agent traces, costs, workloads, build identities, raw measurements and reproduction scripts.

Plot tested and verified quality against total budget for each workflow and computation. Show individual searches, completion rates, distinct candidates per unit of effort and the matched verification curves. Report where rankings cross, whether the advantage persists and whether setup was recovered within the observed budget. Explain whether proof effort, search decisions, code generation, measurement or limited diversity constrained the result. More verified candidates alone do not establish better search.

Defer the comparison of absent, sparse and dense historical evidence. Preserve enough information to test transfer in [Experiment 23](experiment-23-property-discovery.md). Use any demonstrated code-generation bottlenecks or loss of control over lowering to inform [Experiment 24](experiment-24-typed-low-level.md).
