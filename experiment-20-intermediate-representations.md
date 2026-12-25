# Experiment 20 — Do intermediate representations help verification?

**Completed.** [Results](experiments/20-intermediate-representations/report.md) · [Reproduction and audit](experiments/20-intermediate-representations/reproduce.md)

## Question

Given the same specification and optimised Lean implementation, what helps an agent produce a mechanically checked correctness proof? Separate the value of seeing intermediate programs, knowing which properties to establish and having checked proofs available for reuse.

In [Experiment 18](experiments/18-retained-evidence/report.md) and [Experiment 19](experiments/19-silent-preconditions/report.md), maintainers could succeed by delivering a Rust patch that passed the acceptance checks. Some opened Lean sources, but those tasks did not require a proof. Here the proof is the deliverable. Hold the final implementation and its intended behaviour fixed throughout each comparison.

## 20.1 — Prepare and calibrate the problems

### Choose distinct proof obligations

Use a fused filter/map/reduction for initial calibration. Reserve three problems for scoring.

| Scored problem | Public behaviour to specify | Main proof difficulty |
| --- | --- | --- |
| Stable array compaction | Return exactly the elements satisfying a predicate, in order and with multiplicities preserved | Relate the written prefix to the processed input while preserving unread elements |
| Bit-packed sets | Relate operations on packed words to membership in a finite set, defining invalid indices and the partial final word | Connect logical indices, word boundaries, masks and finite-width arithmetic |
| Ring buffer | Relate sequences of queue operations to a list model, including returned values and behaviour at capacity and on empty input | Preserve the representation invariant across wraparound and successive state changes |

For compaction, start with a list specification, then a fresh-array implementation and an indexed traversal with explicit partial results. The fixed target uses read and write indices to compact into the input array representation. Freeze what callers observe, including the live length and whether the suffix is accessible. A length alone cannot establish which elements survived. Keep the predicate and element domain general.

For the other problems, freeze the operation set, size and capacity domains, boundary cases and observable state. Choose meaningful changes of algorithm or representation at each intermediate step. Record the reasoning each step might simplify. Keep internal invariants out of the public contract unless callers rely on them.

### Audit the common Lean environment

Pin the Lean toolchain and imports. Before finalising the tasks, inventory library results and try ordinary automation on the proposed refinement steps and final goals. Save the probes, outcomes and remaining obligations. For example, with Lean 4.37.1 and `import Std`, `simp` proves `(xs.filter p).toList = xs.toList.filter p`, and `Array.foldl_filter` supplies a filter/fold fusion law. Neither check establishes preservation of unread elements in a compaction loop.

Keep these facilities available to every arm. Flag steps already covered by the library and identify the new work the supplied material would save. If a proposed final goal collapses to an existing result, use it for calibration and revise the scored task before freezing it.

### Establish feasibility and set the budget

For each problem prepare a common specification, executable target and externally chosen theorem statements. Construct and check the intermediate relationships up to, but excluding, the last step to the target. Audit the exported definitions, lemmas and automation. Exclude the target result and any specialised lemma that restates it under another name.

Independently complete the final proof as a feasibility control. Keep it, its private lemmas and the evaluator tests outside all session environments. Differentially test the implementations on ordinary and boundary inputs. Benchmark the reference and target on a documented workload to establish the optimisation's practical relevance. All arms prove the same source semantics. A proof about Lean arrays establishes neither physical storage reuse nor correctness of the compiled binary.

Pilot on separate instances, including a stateful case if fusion proves too easy to calibrate proof work. Check for both immediate success and a lack of meaningful progress. Use the pilots to set a common wall-time budget and resource limits. Record task revisions and the reasons for them. Do not select tasks according to which arm won a pilot.

## 20.2 — Compare four information conditions

| Arm | Material supplied | Incremental question |
| --- | --- | --- |
| A | Common specification, fixed target, required theorem statements and common libraries | What can agents discover from the endpoints? |
| B | A plus executable intermediate implementations | Does seeing the intermediate programs help? |
| C | B plus statements of intermediate invariants, properties and equivalences | Does identifying useful proof obligations help? |
| D | C plus the checked Lean proofs of those statements, available to inspect and import | What further benefit comes from supplying completed proofs? |

Give C and D the same catalogue of names and fully quantified propositions, rendered as plain text from the checked declarations. In C these are suggestions. Supply no proof bodies, importable theorem declarations, axioms or placeholders for them. Agents in C must establish any result they rely on, including by using common library results. In D document any additional helper dependencies or automation introduced by importing the proofs.

Keep B's executable definitions identical across B–D. Audit any proofs needed to define them, such as termination and bounds proofs. Count this evidence as part of B. Check the differences between packets and import paths before dispatch. All arms may invent intermediate programs, lemmas or invariants, use any permitted proof strategy and ignore supplied material. Only the final contract is compulsory.

### Allocation and stopping rule

Freeze the tasks, packets, evaluator, trust policy, budget, randomisation seed and scoring rules before dispatch. Run four randomised complete blocks. Each block contains one fresh session for each of three problems and four arms, giving **48 scored sessions**. Use the same prompt, toolchain, common libraries, model settings, permitted tools, cache policy and resource limits. Isolate workspaces from other sessions, earlier answers and hidden material. Record available model and CLI identifiers, start order, concurrency and limits.

Stop after four blocks regardless of the observed ranking. Retain timeouts and failed proof attempts. Replace only documented infrastructure failures under a rule fixed before dispatch, keeping the original records. Report any ceiling or floor. A harder or easier follow-up requires separate calibration and a new comparison.

## 20.3 — Grade the proofs and trace evidence use

### Acceptance and timing

Keep the specification, implementation, required theorem types and permitted dependencies outside the writable solution area. Rebuild in a clean environment with the assigned packet. Have the grader check each submission against the exact external propositions about the fixed definitions. Check transitive axioms against the frozen policy. Record trusted components and any approved computation mechanisms. Before dispatch, test the grader with the feasibility proof and negative controls including a weakened theorem, altered target, proof gap and unapproved axiom.

Timestamp and archive distinct observed solution snapshots, including supporting files, through the deadline. Preserve failed checks, tool errors and unresolved goals. Replay the snapshots in order after the session. The first accepted snapshot must satisfy **all** required theorems together. Record the capture method and resolution, since transient edits can be missed.

Report two primary outcomes per problem and arm.

- **Completion within budget.** Count a session once if any snapshot captured by the deadline passes offline grading. Also report whether the final submission passes and retain any subsequent regression.
- **Time to first accepted proof.** Measure from launch to the earliest passing snapshot, charging the full budget to sessions without one. Report the mean across all assigned sessions alongside individual observations. Record full-turn time and evaluator replay cost separately.

Record cached and uncached input, output and available inference counters, Lean checking time and failed attempts. For incomplete work, describe independently checked partial results, remaining obligations and recurring failure points. Give no partial credit towards acceptance. Proof length and tactic counts are descriptive only.

### Which material was used?

For each accepted proof, inspect the elaborated proof term and follow declaration dependencies transitively. Distinguish references through proof bodies from names appearing only in types or in the fixed target. Record direct and indirect dependencies on supplied programs, supplied theorems and relevant common library results. Compare the first accepted and final proofs if they differ.

Separately review commands, drafts and new definitions for evidence that agents inspected a file, reconstructed an equivalent invariant, adopted the supplied decomposition or took a different route. Record these observations independently. A file read cannot establish influence, and an absent dependency cannot rule out an idea learned from reading. Report the number and role of new definitions, invariants and lemmas, including those invented in A.

## 20.4 — Interpret the results and price reuse

Report individual sessions and within-problem comparisons for B versus A, C versus B and D versus C. Show variation across blocks. The session is the unit of replication. Four repetitions per cell support an exploratory comparison. D gives access to proof source as well as reusable theorems, so use dependency evidence to qualify any attribution to mechanical reuse.

Record common environment and reference preparation separately from the incremental cost of each intermediate implementation, property statement and proof. Include authoring, generation, checking and observed upkeep. Separate research-only controls and grading from costs a future user would incur. Avoid charging the same work twice when statements were extracted from proofs.

Where success rates are comparable, estimate the number of similar uses needed to recover each investment. Divide incremental setup cost by the positive per-use saving after recurring checking and revalidation, rounding up. Use consistent units and show sensitivity to observed variation. If savings are absent or too uncertain, report that no break-even point was established. Where success rates differ, show additional completions at equal budget alongside costs. Reuse across future tasks remains a projection.

Retain the contracts, library probes, generators, frozen manifests, intermediate programs, statement catalogues, proofs, submissions, grading scripts and raw observations under `experiments/20-intermediate-representations/`. Release the feasibility proofs after scoring.

Identify which abstractions were rediscovered, which proof obligations remained difficult and which supplied results saved enough work to merit further study. Use those findings to revisit [Experiment 21](experiment-21-verified-development.md) before committing to a development workflow comparison. This experiment measures the value of supplying an existing derivation. Constructing and maintaining one through a specification change remains a separate question.
