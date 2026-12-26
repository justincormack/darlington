# Experiment 26 — Diversity, density and the compiler as an estimator

**Can agents discover promising implementation strategies while conventional compilers and automated search cheaply refine them? Can the compiler reveal the potential of a strategy before substantial optimisation work is invested?**

[Experiment 25](experiments/25-verified-exploration/report.md) checked 200 definitions yielding 100 distinct linked computations. Stratified sampling of 20 workers nearly saturated the measured performance opportunities in that family. Unrestricted agents delivered 20 of 21 competitive results against 12 for each dense workflow. The initial family only became competitive after incorporating an unrestricted agent's discovery. Proof reuse worked, but additional density within the family contributed little to delivery quality.

This suggests two separate decisions. **Which seeds deserve more work? Given a small, diverse portfolio, should the next unit of effort go into local refinement or unrestricted exploration?** A useful ranking could still cost more than refining every seed. A successful hybrid could owe its advantage entirely to diversity. Test both possibilities independently.

## 26.1 — Questions

1. How much of the achievable improvement comes from discovering different strategies rather than refining an existing one?
2. How predictive is the performance of a minimally optimised, normally optimised or more extensively compiled implementation of its performance after further refinement?
3. Can a hybrid of agent discovery, compiler optimisation and automated refinement beat either agent-only or dense-search-only optimisation at the same budget?
4. Can we allocate effort adaptively between discovery, refinement and validation? When should we stop refining a strategy or abandon it?

A compiler can improve almost every strategy while reversing their rankings. Judge the estimator by which opportunities it preserves at a given cost. Inspect the actual compiler decisions behind reversals. An optimisation level alone says little about how many alternatives the compiler considered.

## 26.2 — Computations and implementation families

Start with Rust and the native compiler controls from [Experiment 10](experiments/10-rust-compiler-optimisations/report.md). Give every arm the same specification, safety obligations, public tests and independent evaluation oracle. Record formal evidence separately. A Lean replication is optional.

Aim for two tasks with room for optimisation, including one application hot path.

- **Repeated batched exact lookup in an immutable collection.** Return the answer for every query in order, including duplicates and misses. Specify duplicate-key policy, values and integer semantics. Consider sorted search, merge-style traversal of sorted query batches, hashing, flat/indexed layouts and batching. Include construction/preprocessing, sorting and output reordering costs; separate one-shot from amortised use at declared query counts and memory budgets.
- **Filter/aggregate pipeline over structured records**, preferably extracted from an existing project or a realistic small application. Vary fusion, materialisation, column/row layout, grouping, index strategies and traversal order under fixed output/overflow/ordering semantics. Include skew, selectivity, clustering and working-set size.
- A previously studied scan, compaction or capped encoder may serve as a small reproduction/control rather than the sole task.

Start with lookup and the structured pipeline. For lookup make the reuse horizon part of the request. At horizon B, score total elapsed time to construct the data structure from the common input and answer B batches, including any conversions, allocation and teardown required by the contract. Report index construction, per-batch time and peak live bytes separately. Include B = 1 and a declared repeated-use case. For the pipeline, start from the same physical input and finish at the same consumer. The selector sees only facts genuinely available at that point. Charge sampling or dispatch if it must discover others.

Before the pilot, cap time for task preparation, generator authoring, agents and host runs. On disjoint calibration data, estimate noise, cost per action and the number of structurally distinct families that fit. Use 5% as the provisional practical margin. Increase repetitions or revise the margin before freezing if noise warrants it. Require a meaningful choice between strategies on at least one task and a measurable within-family opportunity somewhere in the study. Keep a flat task as a negative control. Allow one replacement within budget and report inconclusive contrasts if opportunities remain too small. Never require a successful compiler prediction or hybrid win to continue.

### Classification and holdouts

Define **strategy family** before observing scored performance. Use structural attributes (algorithm, representation, number and dependence of traversals, preprocessing/index structure, communication and ownership), not success or speed. Refinement includes local choices such as unroll width, loop expressions, allocation policy within a fixed representation, inlining and instruction choices. Some changes straddle the boundary; record them as ambiguous and reanalyse with coarse/fine classifications. Record ancestry and compiler fingerprints independently. Do not count two different names, constants erased by optimisation, or equivalent emitted workers as independent discoveries. Do not label every fast result a new strategy retrospectively.

Aim for 5–10 families per task and two independently authored seeds per family where possible. One weak implementation can make a strong strategy look unpromising. Record the idiomatic baseline and competitive known algorithms separately. Classify from source before seeing timings. For example, building a hash index instead of binary searching is structural. Unrolling the same probe loop is local. Freeze the classification of boundary cases such as switching key layout. Use the [Experiment 25 graph controls](experiments/25-verified-exploration/fingerprint.py) as a starting point, including reachable callees, constants and a check for hidden dispatch.

Freeze contracts, workload regimes, metrics, budgets, toolchain, resource limits and splits before scoring. Separate pilot, development, public search, independent confirmation and sealed reserve inputs. Hold out whole ancestry groups for ranking policies. Test new workloads on familiar families and new families on familiar workloads separately before combining the shifts. With few families, prefer a simple predeclared rule and leave-one-family-out diagnostics over fitting a flexible model. Keep the corpus and winners out of live search packets.

## 26.3 — Matched landscape and multi-fidelity study

Generate a corpus of seeds from fresh agent sessions and conventional implementations. Retain unsuccessful and initially slow strategies. For each runnable seed compile the **same source** under pinned settings, initially O0, O1, O2 and O3. Add size optimisation if relevant. Hold overflow checks, panic behaviour, target features, ABI, LTO, codegen units and dependency builds fixed. Include ordinary Cargo release separately if it differs. Record compile/link costs, cold/warm builds, executable identity, code size, memory and runtime. Collapse duplicate computations for diversity counts. Keep the actual measurements and costs of each build. [Experiment 17](experiments/17-compiler-effort/report.md) showed that placement alone could change whether a build qualified.

Cross compiler effort with **measurement effort** on a small fixed subset. Compare a quick sample and a longer run of the same executable on the same distribution. Include the eventual delivery compiler with the quick sample. This tests whether any savings come from compiling faster or timing fewer inputs. Keep cheap measurements and confirmation samples independent even when the executable is identical.

Give each selected seed an equal, predeclared refinement allowance on each of these routes.

- An automated search over a small set of local transformations or parameter variants.
- A fresh agent refining the implementation within its family.
- An agent with the automation, where affordable.

Choose the deep cohort before looking at cheap scores. Prefer all seeds or draw a balanced random subset with the same number per family. Restrict shortlist comparisons to pools with observed outcomes for every candidate. Give each refinement route the same starting source, ordinary delivery compiler, public workloads and total allowance. Hide cheap rankings and other routes' results. Record structural escapes separately. If an agent leaves the family, retain its last eligible in-family nomination and charge the attempt. Repeat a subset with a longer horizon or another independent agent.

### Define what a cheap measurement predicts

Fix a single delivery backend and refinement horizon. Each route nominates one implementation per seed using public evidence only, with the unchanged seed available. Measure those nominations on independent data at the delivery backend. Keep the following outcomes separate for each task, workload and route.

| Outcome | Comparison | Decision |
| --- | --- | --- |
| Starting quality | Delivery build of the untouched seed against a common reference | Could we ship it already? |
| Attained quality | Delivery build of the nomination at the horizon against that reference | Which seeds should survive screening? |
| Return on refinement | Untouched time divided by nominated time on paired inputs, with work spent | Where should the next allowance go? |

Attained quality is the primary prediction target. Report how much a cheap score adds over knowing starting quality when predicting **return**. A ranking can be accurate simply because good seeds stay good. Keep the best confirmed result anywhere on a trace as a separate descriptive bound. Never select the winning route, seed or checkpoint from reserve timings.

Use a fixed number of seeds per family for family comparisons. For the primary ranking choose a representative per family before timing, then repeat with the other seed where available. For a secondary best-of-seeds policy, charge for evaluating every seed it sees. Show seed-level results and sensitivity to changing the representative. Replay shortlists of one, two and all families, adding an intermediate size if warranted. Primary screening loss is the ratio of confirmed time of the best eligible survivor to that of the best eligible member of the matched pool, at the same refinement horizon. This retrospective opportunity loss is distinct from the time of the survivor actually nominated by the policy. Report empty or entirely infeasible shortlists as failures. Count a harmful elimination only if no survivor is within the frozen margin of the pool best.

Report screening diagnostics by task and workload.

- Rank correlation, ties inside the practical margin, and material ranking reversals after refinement.
- Recall of competitive families, harmful eliminations and the calibration of predicted gains.
- Total compilation, linking, execution and selection costs at matched recall or loss.
- Incremental value over a source-only rule using structural attributes.

Compare rankings within each task/workload and across workload changes. Fit any predictive ranking policy only on development families, then freeze and evaluate on held-out families and workloads. Avoid using the final reserve as training feedback. Report counts and denominators by independent ancestry group. Timing repeats measure noise within each group. Analyse code shape and representative reversal cases. Is a strategy intrinsically promising, or merely favoured by a particular compiler? Repeat selected reversals under comparable alternative settings or another target if available.

Treat O0 carefully: unoptimised abstraction overhead may dominate, and debug semantics may differ. If a setting cannot give a meaningful equivalent executable, state why. A failure of O0 to predict anything is itself a result. Compare compilations at different effort levels both with and without including their costs. Track whether a low-cost compiler is a better *ranker* than a high-cost one, rather than presupposing that higher optimisation is better.

## 26.4 — Search policies under equal expenditure

Run an independent delivery comparison. Every contender starts from the same specification, baseline, benchmark interface, ordinary compiler, and public workload description. Freeze budgets after the pilot, with multiple checkpoints spanning early and later returns (e.g. 2, 5 and 15 minutes under identical resource limits). Use at least three independent agent campaigns per condition where practical. Randomisation seeds alone do not make one agent trace multiple independent trials.

### Primary allocation test

Within each task and block, use a separate discovery session to produce a small portfolio, initially one eligible seed from each of three to five different families. Choose by a frozen diversity rule on public evidence and retain any shortfall. Freeze the exact source, measurements, assumptions and remaining budget. Freeze a nomination from the portfolio alone. Then give each continuation an identical snapshot and the same **active** allowance. Release no reserve scores until all nominations are final.

- **Local agent** gives a fresh agent automated refinement tools and permits changes within the supplied families.
- **Open agent** gives a fresh agent the same tools and permission to introduce a new strategy. It can also choose to keep refining.
- **Automation alone** runs the fixed refinement policy on the same portfolio without further agent input.

Nominate one delivery per fork. Charge discovery once to each complete route and report the incremental comparison from the fork. Record what the agent actually did. Compare the two agent continuations to measure the value of permission to leave the portfolio. Compare the local agent with automation alone to measure the value of agent direction within it. Neither establishes who discovers the better starting portfolio. Count the shared discovery session as a single block. If resources are tight, protect this comparison, the matched estimator study and an unrestricted baseline before adding adaptive policies.

### End-to-end policies

| Arm | Search policy |
| --- | --- |
| C · compilation | Common baseline compiled with standard settings. Optionally search a bounded set of compiler flags and PGO where genuinely comparable; charge profiling/builds. |
| D · dense refinement | Fixed starting family, systematic/stratified local source variants and compilation. No open-ended algorithm changes. |
| A · unrestricted agent | Agent proposes, tests and refines alternatives, with ordinary compiler access; no supplied refinement machinery. Allow it to build its own automation on the clock. |
| H · hybrid, fixed policy | Agent proposes diverse seeds. A predeclared inexpensive compiler-based shortlist and automated local refinement allocate a fixed share of the budget to promising families. |
| X · hybrid, adaptive allocation | Same tools as H; an agent or simple policy decides when to explore a new family, compile at a different fidelity, refine, or validate an existing candidate. |

Use both cold-start and shared-infrastructure accounts. Charge construction of the refinement library, feature extraction, training any estimator, preparing candidate families and profiles to the workflows that need them. The common matched landscape is study-only unless explicitly supplied and costed equally. Do not give the hybrid free investigator-discovered winners. Use the same backend default for final eligible delivery (with optional backend choices reported separately). All arms face the same end-to-end correctness, resource and performance criteria.

Freeze H's screening rule, discovery share, shortlist size, per-family refinement minimum and validation reserve on development data. Specify what happens when a generator cannot refine a new strategy. Permit the unchanged seed, charge any adapter work and record unsupported cases. Give D the same local tools and choose its starting family before scoring. Record a no-screening control that spends the saved screening cost directly on refinement.

Ablate the shortlist on an identical recorded discovery stream using random selection, structural stratification, minimal-build timing and delivery-build timing. Hold the refinement allowance fixed first, then debit screening from a fixed total. Replay only decisions for which the needed measurements and continuations exist. X may change what gets discovered. Only a live comparison can measure that feedback. Require X to log the current evidence, alternatives, expected benefit and stopping decision before the next result is available. Keep it exploratory if the pilot cannot support replicated blocks.

Log every action as discovery, refinement, compilation, measurement, validation or ambiguous. Charge time spent reasoning, building, timing, checking and waiting for required tool results. Exclude imposed waits for the next request from active budgets. Also record elapsed time, host CPU, inference, cache state and concurrency. Give all arms the same access to batching and warm dependencies. If a cheap build can be shipped or reused, charge it only once. Separately time preparation and retain missing costs as unknowns.

At each checkpoint freeze one nomination using public evidence. If validation fails on the clock, the policy may nominate a previously eligible fallback instead. A failed hidden check is a failed delivery. Never promote a runner-up retrospectively. Report eligible coverage, competitive delivery within the frozen margin of a predeclared independent reference, and time ratios for eligible pairs. Include unchanged baselines, slower feasible deliveries and missed deadlines explicitly. Use the campaign as the unit of replication. Measure paired absolute times as well as ratios to a common linked control, randomise order, check sibling load, and confirm material reversals across seeds and verified placements. Separate startup from steady state. Use fixed workload weights and hard limits, with per-regime results alongside aggregates.

Show the distribution of gains, saturation within families and the cost of polishing weak seeds. Record rare large improvements and families rescued by a first refinement. Plot discovery by ancestry and count distinct linked workers separately.

## 26.5 — Interpretation and artefacts

Make three independent decisions in the report.

1. **Screening.** Recommend an estimator only if it preserves competitive families more cheaply or reduces loss at equal cost against structural sampling and the no-screening control on held-out data.
2. **Continuation.** Identify whether the same portfolio gained more from local work or permission to leave it. Attribute any difference to the actions actually observed, including agent-built automation.
3. **Delivery.** Compare the hybrid against both unrestricted discovery and dense refinement at matched expenditure. State whether the conclusion changes after charging setup, or remains unresolved with the available blocks.

Limit conclusions to the measured horizons, generators, workloads and toolchain.

Retain under `experiments/26-diversity-density/` the pilot, frozen protocol, task source and specifications, strategy/ancestry manifest, compiler and generator commands, seeded streams, active and setup cost records, proofs where applicable, failed attempts, paired raw timing data, worker fingerprints, scripts and report. Plot fidelity-versus-regret and quality-versus-cost, with family saturation curves. Identify the cheapest useful estimator and whether it changes allocation decisions, not just its absolute optimisation gain.

Run independently of [Experiment 27](experiment-27-representation-optimisation.md). Its findings on strategy selection inform the choice of contrasting implementations in [Experiment 29](experiment-29-portable-verification.md).
