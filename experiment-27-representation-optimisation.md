# Experiment 27 — Representation and optimisation: where should agents work?

**Are high-level representations better for discovering different strategies and low-level representations better for refining them? Does mechanically checked low-level structure change this trade-off?**

The preceding experiments mostly used ordinary source languages. [Experiment 24](experiments/24-typed-low-level/report.md) stopped before building a typed machine-oriented representation because a concrete resource gap was repairable at the caller boundary. That was a useful choice for that experiment but does not answer whether a different representation improves agent work. [Experiment 25](experiments/25-verified-exploration/report.md) also found that a verification-friendly parameterised loop could retain unwanted policy tests in native code; explicit specialisation sometimes made the code slower, and a literal loop could reuse the invariant.

Test representations as environments for different activities, not just as compiler outputs. In particular test the possibility that agents can work very effectively in assembly, and whether retaining types, modularity and enforcement makes it more useful.

## 27.1 — Questions

- Does level of abstraction change the frequency and quality of structural discoveries, local refinements, semantic changes and correctness arguments?
- Does a machine-oriented typed representation retain the advantages of assembly while preventing useful classes of errors?
- Is any advantage due to the availability of information, the ability to enforce it, or the underlying level of representation?
- Does one representation dominate, or is there a measurable interaction between representation and activity?

These are independent questions. Lower-level code might permit a wider set of instructions than source but hide the opportunity for algorithmic change. A high-level language may express an operation but depend on unpredictable compiler recognition. A checker may reduce invalid candidates but increase time or constrain exploration. Do not assume any of these outcomes.

## 27.2 — Choose tasks and construct matched representations

Select two computations with measurable scope for both structural and local changes. Prefer a small kernel and a moderate multi-function task with an actual calling boundary. Start the pilot with the following pair. Keep an independent specification and oracle, in Lean where practical.

| Task | Structural opportunity | Local opportunity | Caller variation |
| --- | --- | --- | --- |
| Stable compact-and-sum on fixed-width words | Change between direct emission and counting or blocking followed by emission | Predicate lowering, unrolling, vector lanes and tails | Offset slices and exact remaining output extent |
| Batched range counts over immutable bitmaps | Scan per range, group overlapping requests or build a prefix index | Word traversal, population count, partial-word masks and accumulator chains | Change batch reuse and the alignment supplied by the producer |

For the second task return counts in request order, including empty, repeated and overlapping half-open ranges. Include index creation, scratch space, conversions and restoring order at a fixed reuse horizon. Keep the caller independently compiled. Use disjoint workloads and new starting implementations even if another experiment uses a related task. If the pilot replaces a case, retain its failed controls and reason.

Define the mathematical computation, word arithmetic, supported size domain, alignment, buffer extents, aliasing, output order, observable side effects and calling obligations. Specify which conditions are guaranteed by the caller and which require checking. Include cases where the caller stops providing an optional property. Keep all ordinary evaluation inputs inside the published contract. Test withdrawal of a required guarantee only as a separately announced maintenance change, with a new interface or checked adapter. Do not silently strengthen a precondition in one representation to allow a faster implementation.

Pin the host ISA and permitted feature set. Use one public calling convention, common allocation and scratch interfaces, input layouts and output ownership rules. Prefer Rust with a small fixed ABI wrapper for H when this avoids representation conversions. If Lean is chosen, account for boxing, ownership and conversion at the same observable boundary. Freeze the editable modules and available operations. Supply equivalent access to allocation, sorting, intrinsics and other shared helpers where the task requires them. Include their executed work and reachable code. Distinguish a missing operation from a difference in how readily a representation expresses it.

Prepare matched implementations of the same initial algorithm and, where possible, equivalent local choices. Audit each start for traversals, layout, dispatch, checks, vectorisation, work moved into helpers, linked size and timing. Use competitive starting points in every arm. Record any advantages introduced by hand preparation or compiler lowering. Verify the same initial native computation in arms that differ only in information or checking.

Before the scored sessions, try a matched structural change and a matched local change on disjoint pilot cases. Inspect whether each reaches the intended code. Keep the worked solutions out of scored packets. Use the same starting strategy for both activities within a block. If an arm already emits the intended local optimisation, retain that as evidence of compiler assistance. Seek a second matched start with remaining opportunity, or label this contrast ceiling-limited. Never deliberately degrade a single arm to create headroom. Report both absolute delivery and improvement over each supplied start.

### Proposed representation arms

| Arm | Material and editing environment |
| --- | --- |
| H · high-level typed source | Idiomatic executable code with the independent specification, ordinary language typechecker, standard compiler. Consider abstract reference versus explicitly optimised source as a secondary matched comparison. |
| M · typed machine-oriented code | Explicit operations, control flow, layouts, word/vector types and memory operations, with a defined lowering to the pinned machine. Use an existing suitable representation/toolchain where practicable. |
| A · ordinary assembly | Native assembly with meaningful symbols, function boundaries, calling contract and independent specification. Normal assembler and executable tests. |
| S · structural information | Same assembly (or same low-level editable IR as T), plus readable types, memory extent/alignment, register roles, basic-block and interface invariants. Information is advisory, not mechanically enforced during work. |
| T · checked structural information | Identical editable text and annotations to S, but a mechanical checker provides diagnostics/enforcement of the chosen properties. |

H/M/A compare language and toolchain bundles. Keep three contrasts distinct.

- **H versus A** measures the interaction between representation and activity. Include M in the same blocks if an existing reproducible machine-oriented toolchain can support both activities. Choose it before scoring. Record what its types actually guarantee.
- **A versus S** measures the effect of supplying additional structural information only when both use the same assembly grammar, commands and edit permissions. If S uses a restricted IR, supply an unannotated version of that same IR as the information control or leave this contrast unresolved. Essential caller and correctness obligations remain visible everywhere.
- **S versus T** measures the combined effect of live diagnostics and enforced admission. Use identical editable code, annotation content, authoring requirements and lowerer. If feasible add a diagnostic-only condition with the same checker to separate feedback from blocking. A comparison with advisory text alone cannot isolate those mechanisms.

Allow equivalent analysis tools and access to emitted code. Keep final implementations in their assigned representation. In H, record compiler intrinsics separately and exclude inline assembly or delegation of the edited kernel to a lower-level library. In A, S and T, record external code generation and translation for analysis. Do not count a compiler-generated drop-in replacement from a different editable language as a discovery in the assigned arm. Freeze permitted macros and generators for all arms.

### Minimal typed low-level mechanism

Start with one actionable property and an existing assembler or lowerer. Prefer a sidecar over a common low-level text. For example, prove that a vector memory operation uses an aligned address and stays within its declared slice including the final partial iteration. If only one obligation is tractable, state the smaller claim. A second property might concern preservation of a live register across a call. Record the actual guarantees. Word and vector types alone give little evidence about memory extents.

For each checked fact, distinguish trusted entry assumptions, facts derived along control-flow edges and obligations at individual operations or calls. Treat annotations as claims to validate. Recompute facts at joins, across back edges and after register writes or calls. A stronger annotation must never grant a stronger caller guarantee. Bind the result to the exact source, annotations, external interface, instruction expansion and emitted object. Invalidate it when any relevant input changes. Verify that erasing annotations leaves the native computation unchanged. If the checker sees only a model, identify who checks correspondence and what remains trusted.

Calibrate the checker on valid alternatives and deliberately incorrect ones (wrong tail, incorrect extent, misuse of alignment, overwritten live register, broken caller assumption, unsafe alias). Include correct implementations with different algorithms to test expressiveness and false exclusions. Define the trusted instruction semantics, lowering/assembler, runtime/ABI assumptions and unchecked operations. Unknown is not a proof of safety. An unsupported instruction should produce a documented unknown or be outside the frozen grammar. Do not make T a weaker optimisation environment by silently removing primitives accessible to S. Include aligned/unaligned alternatives, or use the same restricted grammar for the matched S/T comparison and report broader native comparisons separately.

Use three checker outcomes. **Accepted** establishes the stated property within the model. **Refuted** has a reproducible counterexample or a definite violation. **Unknown** includes unsupported instructions, unproved obligations, timeouts and stale evidence. T requires acceptance before nomination. Record the exact reason and allow repair on the clock. Passing examples do not turn unknown into accepted. A refuted case may also expose a model or checker defect. Validate such cases independently.

Run the checker offline over **every recorded S attempt**, including abandoned candidates, without disclosing its output during search. Keep the same records for T before and after any repair. Preserve the first failing source, diagnostics, time to the next build and cost of re-establishing the property. Compare S nominations under a simulated admission rule only as a descriptive counterfactual. Live T may have changed the entire search.

Finish every arm on a common independent gate. Check outputs, untouched regions, required caller state, ABI preservation, resources and stated preconditions. Include boundary lengths, shifted slices, vector tails, overlap cases allowed by the interface and transitions between callers. Use a separate instrumented or reference execution for diagnostics and an uninstrumented build for timing. Apply the same pre-execution checks and isolated test environment to all arms. Record excluded or unevaluable candidates. Report common empirical eligibility and any stronger assurance separately.

### Pilot and continuation decision

Set separate preparation limits for matched starts, the oracle, checker development and validation before authoring. Charge annotations, checker maintenance and failed designs. Require the checker to accept the baseline and at least two materially different valid implementations of the selected activity. Include corrupted annotations, stale certificates, and a valid unsupported alternative among the controls. Require no known false acceptance in the frozen negative controls. This finite test does not establish soundness. If a defect appears during scoring, retain the original outcome, suspend affected assurance claims and replay the affected controls after repair.

If T cannot meet those controls within budget, continue H versus A and any feasible matched information comparison. When the checker supports local refinement only, restrict **that contrast** to local work. Keep the broad native comparison open to structural changes. Predeclare a small, separate repair task with a known conditional mistake, matched across S and T, even if no spontaneous diagnostic fires. Report induced repairs separately. [Experiment 24](experiments/24-typed-low-level/report.md) shows why an uneventful gate is insufficient evidence of a repair benefit.

## 27.3 — Tasks: distinguish discovery from refinement

Prepare separate tasks and sessions. Do not let a successful earlier scored agent solution give one later task a free start. Hold out inputs, change requests and where possible a second implementation family.

1. **Understanding.** Explain the strategy, identify invariants, resource behaviour and preconditions; predict what changes when caller assumptions vary. Use questions with independently checkable answers, including misleading plausible ones. Assess correctness of conclusions rather than prose length.
2. **Structural optimisation.** Seek a materially different algorithm/traversal/representation improving a workload objective under a fixed contract. Permit substantial changes within the assigned representation. Count strategy discoveries using definitions independent of performance, as in [Experiment 26](experiment-26-diversity-density.md). Record proposals that the representation cannot express or the agent cannot implement.
3. **Local refinement.** Keep the algorithm and layout fixed. Target instruction selection, branch structure, unrolling, register/stack use, scheduling, bounds check removal or vectorisation where compatible. Freeze allowed structural invariants and check for escapes separately. Carry any ceiling limitations identified in the pilot into the interpretation.
4. **Semantic maintenance.** Make a modest meaningful change (e.g. bounded result counts, changed arithmetic or a new caller mode). Preserve the interface/observables not explicitly changed. Include one case affecting a previously valid conditional optimisation. Grade both behaviour and preservation of prior guarantees.
5. **Correctness.** Establish the changed implementation against the common contract. For a selected task compare direct proof/equivalence, local certificate reuse, and the guarantees already provided by the type system/checker. Record proof coverage and correspondence, including exactly which machine properties remain trusted. A successful test is not a universal proof.

### Minimum balanced design

Protect the two activities and the common H/A comparison first. With three blocks this is 2 tasks × 2 activities × 2 representations × 3 blocks, or **24 sessions**. Add S/T on one supported task across both activities for 12 more, or six for a local-only checker. Reuse A as the annotation control only under the matching conditions above. Add M across both tasks for 12 sessions if feasible. If M also serves as a matched control, count the shared sessions once and document the overlap. Budget the induced repair pair and other secondary work separately.

Use one fresh session per cell per block. Pair by task, starting strategy, objective, workload seeds, model configuration and host conditions. Randomise order and core assignment within blocks. Deliver only the assigned packet. Withhold worked pilot solutions, other agents' output, hidden evaluation, and later change requests. Freeze the same active budgets and early and late checkpoints for all primary cells. Include time spent reading annotations, translating, building, inspecting, obtaining diagnostics, waiting on required tools, repairing and validating. Keep imposed idle time, elapsed time, inference and host CPU separate. Record setup independently for a cold-start account.

Use identical performance objectives for discovery and refinement. Define the boundary for each task before scoring. For example, changing the bitmap index is structural, while unrolling a fixed word traversal is local. Judge proposals, implemented changes and changes surviving lowering separately. Classify attempts from source without timing results, including ambiguous cases. Require a genuine structural change for discovery credit. A local optimisation alone earns no discovery credit. Exclude changes to a fixed algorithm or layout from the refinement score. Record all such attempts separately. An unchanged starting worker remains an eligible fallback and earns zero improvement. Record whether the representation constrained the idea, implementation, verification or emitted result.

Use common workload splits, references and semantics. For selected successes and failures, trace the intended decision from the edit through the compiler output to the actual linked code. Record residual branches, spills, helper calls or lost specialisation. Where possible compare the same decision encoded at both levels using the same backend or a direct native equivalent.

## 27.4 — Outcomes and analysis

The central prediction is an **interaction**. For each eligible nomination compute the weighted mean of `log(starting time / delivered time)` over paired workloads, using weights frozen in the pilot. Call this the gain. Within each task and matched block calculate the following contrast.

```text
interaction = (gain H discovery − gain A discovery)
            − (gain H refinement − gain A refinement)
```

A positive value favours H relatively more for discovery. Report the two component differences as well. A true crossover requires H to lead on discovery and A on refinement by meaningful margins. Repeat for M where available and show absolute delivered times against the same common reference. Report a reversal between relative gain and delivered performance as a starting-point or ceiling issue to investigate.

Freeze a practical margin from pilot noise before scoring, initially 5%. At each checkpoint submit one candidate using public evidence only. A previously eligible fallback may be chosen on the clock. A hidden failure remains a failed delivery. Report attrition and eligibility across **all** sessions, the interaction on complete blocks and a sensitivity analysis giving failed deliveries the unchanged baseline's gain. Never substitute a reserve winner. Use campaign blocks as independent observations, show individual results with such small samples, and avoid claims of equivalence from an inconclusive contrast.

### Information and enforcement

For the matched low-level comparisons, use the fraction of sessions delivering a **correct, eligible improvement** beyond the margin as the primary practical outcome. Report final assurance separately. Report both the fraction of sessions with any invalid attempt and the fraction of evaluated attempts that were invalid. A gate may look effective simply because fewer candidates were tried. Show time to the first eligible improvement, repairs, timeouts, useful candidates excluded and the best independently confirmed performance forgone. Keep live and induced errors in separate tables.

For every arm also report strategy and variant counts, linked diversity, reachable size, resource use, token counts where available, generation and checking costs, and the number of modules and interfaces affected by changes. Trace the reasons for build failures, proof gaps and missed opportunities.

Measure warm steady state and fresh processes separately with shuffled paired trials and sibling-load checks. Charge preprocessing and dispatch moved across the interface. Confirm material gains and reversals at multiple verified placements. Report host, ISA, model and workload limitations.

## 27.5 — Deliverables and decision

Under `experiments/27-representation-optimisation/` retain the selected source/representation pairs, semantics and annotation/checker definitions, proof/certificate scope, negative and positive controls, frozen protocol and assignments, task packets, agent records, builds and fingerprints, raw data, reproduction instructions and report. Include examples where the representation revealed or obscured a useful opportunity, and the smallest tooling change that might remedy it.

A result favouring low-level types only when enforcement is enabled is different from one favouring low-level structure with advisory information. A checker that does not fire in live work has not demonstrated repair benefits. A high-level arm that cannot reliably realise a desired instruction choice is evidence about the representation/toolchain bundle, not about the agent's conceptual understanding alone.

Run independently of [Experiment 26](experiment-26-diversity-density.md). The results will inform [Experiment 28](experiment-28-cross-representation.md), which compares single-level optimisation with switching representations and carrying evidence across them.
