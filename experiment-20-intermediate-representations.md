# Experiment 20 — Do intermediate representations help verification?

## Question

Does starting with a simple specification and retaining intermediate program representations make it easier for agents to verify a highly optimised implementation?

Earlier experiments supplied agents with optional proof material during ordinary Rust maintenance. All or nearly all agents succeeded without using it. This is a different question: the deliverable here is a mechanically checked correctness proof, not a patch that passes tests.

Start entirely in Lean. Hold the final implementation and its intended behaviour fixed, so implementation quality cannot confound the comparison. This experiment is a calibration and a first test of the Darlington hypothesis, not a demand to build a new verification language.

## 20.1 — Prepare a problem and a common contract

Choose a small but nontrivial computation. Start with stable array filtering/compaction:

- An abstract list specification describes which elements survive and in what order.
- A straightforward executable implementation produces a new array.
- A fused or explicitly indexed implementation makes the traversal and partial results visible.
- A final imperative-style implementation compacts into the existing array representation with read/write indices, then returns the live prefix (or its length).

Specify precisely what happens to the suffix, the grid/array length, and the returned data. The public contract should describe the complete observable behaviour needed by callers, not dictate the algorithm. Keep the predicate and data domain general enough to require a real invariant. If the actual Lean representation uses persistent arrays and uniqueness-based runtime reuse, do not claim that the semantic proof establishes in-place allocation behaviour.

Use two or three other candidate computations to calibrate difficulty: a fused filter/map/reduction, bit-packed set operations, or stateful ring-buffer/sliding-window operations. Select a small number of scored problems with different proof obligations. Use independent calibration instances; do not select scored problems based on which information condition happened to win.

For each scored problem prepare:

1. A common specification, fixed target implementation and externally chosen theorem(s).
2. One or more semantically meaningful intermediate implementations. They must be different algorithms or representations, not just formatting variations. Record why each intermediate might make the proof easier.
3. Checked proofs of the earlier refinement steps, ending immediately before the final target implementation.
4. An independent completed proof of the final contract, retained outside the agent workspace as a feasibility control. Do not expose the final proof, its private lemmas or evaluator tests to any condition.

The intermediate proof bundle must not already contain the target equivalence theorem or a specialised lemma that simply states it under another name. It may contain general reusable lemmas and the previous equivalences. Audit precisely what it provides.

Ensure all implementations satisfy the common contract, including boundary cases. Run executable differential tests as a sanity check. The final proof, rather than the tests, is the acceptance criterion.

## 20.2 — Compare proof material, not target quality

Randomise independent fresh agent sessions within each problem and condition:

| Arm | Material supplied |
| --- | --- |
| A | Specification, fixed target implementation, common libraries and theorem statement |
| B | A plus intermediate executable representations, without their proofs |
| C | B plus mechanically checked proofs of earlier relationships |

All arms have the same Lean version, libraries, resources, permitted tools, task statement, and budget. Agents can invent their own intermediate programs or lemmas and use any proof strategy. Do not impose a direct proof style on A. The task is to prove the specified target, not to reproduce the evaluator's solution.

Use a small calibration block to set a realistic wall-time or inference budget for proof work; the 110-second patch tasks in 18–19 need not be appropriate here. Freeze the budget, scored problems, evaluator and allocation before starting the comparison. Aim for at least several independent repetitions per problem/condition (e.g. four initially), more for noisy or ambiguous results. Report individual sessions rather than treating theorem checks as independent trials.

Keep environments isolated from other sessions, the repository's hidden evaluator and earlier answers. Record CLI/model identifiers and limits where available. Preserve successful and failed proof attempts, tool errors and intermediate drafts. If acceptance saturates, report the ceiling rather than claiming no effect; use a separately calibrated harder case in a subsequent block.

## 20.3 — Acceptance and measurements

Fix the target implementation, specification, theorem statements and their dependency interface outside the writable solution area. Build the proofs from a clean grading environment using the pinned toolchain. Verify the exact required result about the fixed implementation, rather than merely accepting successful Lean execution. Reject weakened hypotheses, altered definitions, unchecked proof gaps, additional unapproved axioms or tactics that bypass the agreed trust boundary. Check the transitive axioms of each required theorem against a predeclared policy. Record the standard trusted components and any explicitly approved computation/oracle mechanisms. Review proofs for their actual correspondence; do not conflate source semantics with verified compilation.

Measure:

- Proof completion rate, time to first accepted proof and full-turn time.
- Cached and uncached input, output/inference counts where available.
- Number and character of additional definitions, invariants and lemmas.
- Which intermediate implementations/proofs were consulted or independently rediscovered.
- Whether the proof decomposes the same way as the supplied derivation or takes a different route.
- Environment preparation, generation, checking and maintenance costs of the common reference and supplied material, separately from per-session effort.

Proof length and tactic counts are diagnostic, not measures of mathematical difficulty in isolation. Record actual code and failed proof obligations. A shorter proof could rely on a considerable library; account for that where relevant. All arms verify the same target, so no performance claim follows from proof success. Benchmark its runtime only to establish that the optimisation is meaningful on a real workload.

## 20.4 — Decision and report

Report results by problem and information condition. Did the intermediate executable programs help? Did checked intermediate equivalences add value beyond those programs? Did agents supplied only with the endpoints reconstruct similar abstractions themselves? Is any observed gain large relative to authoring and checking the extra material?

A result in which everyone proves the theorem, or in which the direct route wins, is valuable. Do not claim that the best way to build a program has been identified: supplying a fixed derivation is deliberately different from generating one from scratch.

Retain the common contract, problem generators, frozen manifests, intermediate representations/proofs, evaluator feasibility proof (released after scoring), agent submissions, grading scripts and raw results under `experiments/20-intermediate-representations/`. Keep the protocol reproducible without the hidden evaluator entering any agent packet.

Use the findings to choose problems and proof mechanisms for [Experiment 21](experiment-21-verified-development.md). The next experiment will charge the cost of constructing the implementations and derivations and introduce changed specifications.
