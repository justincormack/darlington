# Experiment 26 — Diversity, density and the compiler as an estimator

**Can agents discover promising implementation strategies while conventional compilers and automated search cheaply refine them? Can the compiler reveal the potential of a strategy before substantial optimisation work is invested?**

[Experiment 25](experiments/25-verified-exploration/report.md) checked 200 definitions yielding 100 distinct linked computations. Stratified sampling of 20 workers nearly saturated the measured performance opportunities in that family. Unrestricted agents delivered 20 of 21 competitive results against 12 for each dense workflow. The initial family only became competitive after incorporating an unrestricted agent's discovery. Proof reuse worked, but additional density within the family contributed little to delivery quality.

These results motivate a division of labour, not an assumption that dense search is useless or that source optimisation should replace compilers. A conventional compiler can make many relatively cheap implementation decisions, potentially revealing the value of a new strategy before expensive refinement. This is a multi-fidelity search hypothesis.

## 26.1 — Questions

1. How much of the achievable improvement comes from discovering different strategies rather than refining an existing one?
2. How predictive is the performance of a minimally optimised, normally optimised or more extensively compiled implementation of its performance after further refinement?
3. Can a hybrid of agent discovery, compiler optimisation and automated refinement beat either agent-only or dense-search-only optimisation at the same budget?
4. Can we allocate effort adaptively between discovery, refinement and validation? When should we stop refining a strategy or abandon it?

A compiler may improve almost every strategy but still change rankings substantially. A good estimator is not necessarily the compiler setting that makes the average program fastest. Equally, compiling at a higher optimisation level is not necessarily a search over more candidates. Measure the effect of real compiler mechanisms without treating every optimisation level as literal enumeration.

## 26.2 — Computations and implementation families

Prefer Rust initially: the earlier experiments already established source transformations and native compiler settings there. Use a common specification and independent oracle; optionally repeat one case in Lean. Formal proofs are not the primary treatment in this experiment. Require tests and the same safety/semantic contract in every arm. Record which variants also have formal evidence.

Use at least two non-flat spaces, preferably one with a real multi-component or application-level hot path. Candidate tasks:

- **Repeated batched exact lookup in an immutable collection.** Return the answer for every query in order, including duplicates and misses. Specify duplicate-key policy, values and integer semantics. Consider sorted search, merge-style traversal of sorted query batches, hashing, flat/indexed layouts and batching. Include construction/preprocessing, sorting and output reordering costs; separate one-shot from amortised use at declared query counts and memory budgets.
- **Filter/aggregate pipeline over structured records**, preferably extracted from an existing project or a realistic small application. Vary fusion, materialisation, column/row layout, grouping, index strategies and traversal order under fixed output/overflow/ordering semantics. Include skew, selectivity, clustering and working-set size.
- A previously studied scan, compaction or capped encoder may serve as a small reproduction/control rather than the sole task.

Select the exact tasks after a bounded pilot. Preserve failed pilots. A task where every technique saturates after a handful of workers is an informative negative control, not a good sole test of allocation policies.

Define **strategy family** before observing scored performance. Use structural attributes (algorithm, representation, number and dependence of traversals, preprocessing/index structure, communication and ownership), not success or speed. Refinement includes local choices such as unroll width, loop expressions, allocation policy within a fixed representation, inlining and instruction choices. Some changes straddle the boundary; record them as ambiguous and reanalyse with coarse/fine classifications. Record ancestry and compiler fingerprints independently. Do not count two different names, constants erased by optimisation, or equivalent emitted workers as independent discoveries. Do not label every fast result a new strategy retrospectively.

Pilot several genuinely different families, ideally 5–10 per main task with a practical range of variants. Baseline with ordinary idiomatic implementations and competitive known algorithms. Freeze contracts, workload regimes, metrics, search budgets, toolchain/target, resource limits, and the classification procedure. Reserve entire implementation families and workloads for testing policies learned from development data. Prefer independence by ancestry when splitting generated implementations.

## 26.3 — Matched landscape and multi-fidelity study

Generate a corpus of seeds from fresh agent sessions and conventional implementations; retain unsuccessful and initially slow strategies. Avoid selecting seeds exclusively by optimised runtime. For each runnable seed compile the **same source** under pinned compiler settings, e.g. minimal optimisation, O1, O2, O3, and size-oriented settings where appropriate. Include normal idiomatic release configuration. Verify exact semantics and consistent overflow checks, panic behaviour, target features and ABI. Do not attribute a semantics change to an optimisation. Record compile/link costs, cold/warm builds, executable identity, code size, memory and runtime. If two settings produce equivalent workers, retain the cost but collapse the performance duplicates.

For each seed, spend an equal, predeclared refinement allowance using:

- a small automated set of local source transformations or parameter variants;
- an agent with permission to refine the implementation, preserving the family;
- a combined refinement route, where affordable.

Record both within-family refinements and proposed structural escapes. An escape becomes a separate family; do not credit it as within-family refinement. Evaluate a balanced random subset including poor cheap scores, or all seeds if affordable. Do not refine only leaders and then claim to know the potential of rejected strategies. Use independent refinement sessions, fixed starting sources and comparable budgets. Freeze a deep-refinement horizon before measuring the reserve. Report best **observed** performance at that horizon, not an assertion of true family optimum. Repeat a subset with longer horizons and/or another agent to assess sensitivity.

For each cheap evaluation or combination of evaluations estimate:

- rank correlation with expensive outcomes (with ties and practical noise margin);
- top-k family recall, probability of discarding the eventual competitive family, and regret of the best surviving family;
- number of promising families whose initial ranking is reversed after refinement;
- calibration of the gain from refinement conditional on the cheap score;
- cost of a shortlist at equal recall or regret, including compile, link, run and selection costs;
- whether a cheap result predicts potential beyond a source-only or simple static/structural baseline.

Compare rankings within each task/workload and across workload changes. Fit any predictive ranking policy only on development families, then freeze and evaluate on held-out families and workloads. Avoid using the final reserve as training feedback. Do not treat many timing repeats as independent algorithmic discoveries. Analyse code shape and representative reversal cases. Is a strategy intrinsically promising, or merely favoured by a particular compiler? Repeat selected reversals under comparable alternative settings or another target if available.

Treat O0 carefully: unoptimised abstraction overhead may dominate, and debug semantics may differ. If a setting cannot give a meaningful equivalent executable, state why. A failure of O0 to predict anything is itself a result. Compare compilations at different effort levels both with and without including their costs. Track whether a low-cost compiler is a better *ranker* than a high-cost one, rather than presupposing that higher optimisation is better.

## 26.4 — Search policies under equal expenditure

Run an independent delivery comparison. Every contender starts from the same specification, baseline, benchmark interface, ordinary compiler, and public workload description. Freeze budgets after the pilot, with multiple checkpoints spanning early and later returns (e.g. 2, 5 and 15 minutes under identical resource limits). Use at least three independent agent campaigns per condition where practical; randomisation/sampling seeds alone do not make one agent trace multiple independent trials.

| Arm | Search policy |
| --- | --- |
| C · compilation | Common baseline compiled with standard settings. Optionally search a bounded set of compiler flags and PGO where genuinely comparable; charge profiling/builds. |
| D · dense refinement | Fixed starting family, systematic/stratified local source variants and compilation. No open-ended algorithm changes. |
| A · unrestricted agent | Agent proposes, tests and refines alternatives, with ordinary compiler access; no supplied refinement machinery. Allow it to build its own automation on the clock. |
| H · hybrid, fixed policy | Agent proposes diverse seeds. A predeclared inexpensive compiler-based shortlist and automated local refinement allocate a fixed share of the budget to promising families. |
| X · hybrid, adaptive allocation | Same tools as H; an agent or simple policy decides when to explore a new family, compile at a different fidelity, refine, or validate an existing candidate. |

Use both cold-start and shared-infrastructure accounts. Charge construction of the refinement library, feature extraction, training any estimator, preparing candidate families and profiles to the workflows that need them. The common matched landscape is study-only unless explicitly supplied and costed equally. Do not give the hybrid free investigator-discovered winners. Use the same backend default for final eligible delivery (with optional backend choices reported separately). All arms face the same end-to-end correctness, resource and performance criteria.

Ablate H/X's shortlist: identical discovery stream and refinement allowance using random selection, minimally optimised timing, normal optimised timing, and stratified family sampling. This isolates the value of compiler-based estimation from the mere fact of having search automation. Offline replay on the measured corpus is useful but only answers a bounded policy question; live campaigns test open-ended search.

Log every action as discovery, refinement, compilation, measurement, correctness/uncertainty reduction, or ambiguous. Track remaining budget and accessible evidence. No arm receives hidden reserve outcomes. Preserve nominations at checkpoints; score best eligible candidates on independent reserve inputs only. Report per-workload and aggregate performance, Pareto alternatives if objectives differ, success rates, time and tokens to reach targets, and fitted marginal gain curves by action. Use a practical equivalence margin and retest close results, including process startup, placement, steady-state, host load and caller costs. Cache accounting, parallelism and inference costs must be explicit.

Measure more than the average gain per candidate: new families can have high variance and rare large rewards. Estimate distribution of gains, saturation point within families, probability of useful discoveries, opportunity cost of polishing weak families and the benefit of refining a family enough to make a fair comparison. Show strategy discovery plots coloured by ancestry; count distinct linked workers as a separate measure of density.

## 26.5 — Interpretation and artefacts

Success is not necessarily a single winning workflow. The hypotheses are supported if optimised builds improve cheap shortlisting at realistic cost and/or a hybrid delivers better verified/tested quality than either standalone activity at equal total effort. They are weakened if compiler rankings are no more useful than simple alternatives, if dense refinement adds negligible value, or if unrestricted agents naturally build the most effective automation. Distinguish the benchmark horizon, available generators, language, toolchain and workloads from universal claims.

Retain under `experiments/26-diversity-density/` the pilot, frozen protocol, task source and specifications, strategy/ancestry manifest, compiler and generator commands, seeded streams, active and setup cost records, proofs where applicable, failed attempts, paired raw timing data, worker fingerprints, scripts and report. Plot fidelity-versus-regret and quality-versus-cost, with family saturation curves. Identify the cheapest useful estimator and whether it changes allocation decisions, not just its absolute optimisation gain.

Run independently of [Experiment 27](experiment-27-representation-optimisation.md). Its results can inform the allocation mechanism in [Experiment 28](experiment-28-cross-representation.md).
