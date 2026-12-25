# Experiment 25 — Verification as infrastructure for dense optimisation exploration

**Hypothesis.** Reusable verification infrastructure makes it economically practical to construct, explore, combine and repeatedly select from a substantially larger space of correct implementations than individual or selective verification permits.

[Experiment 22](experiments/22-verified-optimisation-search/report.md) found 210 distinct measured workers across six verified family searches versus 79 across six individually verified searches. Much of the additional coverage fell in an already explored performance range. In a separate comparison on six fixed functions, the mean saving from sharing proofs was smaller than the variation across blocks. The largest compaction gains came from combining algorithms.

[Experiment 23](experiments/23-property-discovery/report.md) found that a worked implementation and proof transferred better than a table of measurements or property advice. [Experiment 24](experiments/24-typed-low-level/report.md) showed how caller behaviour can invalidate a resource assumption even when the functional theorem holds. It also showed how first-use effects can change performance rankings.

The central question is **when the cost of reusable proofs is recovered in actual delivery decisions**. A single deployment may justify proving just one winner. A sequence of changing objectives may reward having a large set of verified alternatives, or having the ability to certify a newly selected alternative cheaply. Measure all three possibilities.

## 25.1 — Questions and decisions

1. **Composition.** Can independently checked changes be combined in previously untried ways? How much new evidence does each combination need?
2. **Proof economics.** For the same executable definitions, what does it cost to certify every candidate, a shortlist or the next requested implementation? Separate reuse of proof design from the timing of certification.
3. **Delivery.** At comparable total cost, which workflow delivers competitive verified implementations across a sequence of workload and resource objectives? How many different implementations does that actually require?
4. **Search.** Which useful choices does dense exploration uncover that a strong unrestricted agent or a smaller sample misses? How often does the best improvement require leaving the family?
5. **Transfer.** Does the full measurement history improve later decisions over a compact portfolio? Can any discovered constraints safely or profitably reduce further exploration?

The core study comprises the pilot, measured construction, held-out composition, matched proof comparison and sequential delivery campaign. Protect those budgets first. Bound the subsequent extension and knowledge-transfer exercises. Pursue constraint discovery only if the landscape warrants it.

Use ordinary executable Lean, the native compiler and the external checking conventions of Experiments 20–24. Functional verification is the primary assurance requirement. Report resource models, sampled native behaviour and any checked correspondence to generated code separately.

## 25.2 — Select a competitive implementation space

Establish an independent mathematical specification, a simple reference and a competitive starter. Fix the observable result, supported input range, arithmetic, public representation and caller obligations across candidates. Require the same information at selection time. Charge any runtime detection, dispatch, conversion and work moved to callers.

### Primary candidate — Segmented inclusive prefix scan

Given an array of UInt64 words and an equally long array of reset flags, return the array of prefix sums modulo 2^64. Reset before adding the current word whenever its flag is set. The first element starts from zero irrespective of its flag. Empty input returns an empty array. Prefer an interface excluding unequal lengths, otherwise define their behaviour. Preserve any required caller snapshot.

Start with a strong single-pass sequential scan. A blocked scan may lose on one core because of its additional work and memory traffic. Establish whether it or another strategy offers a real advantage before investing in its proof library. Keep parallel execution outside the main comparison unless equally available to all workflows.

Investigate a subset of these interacting choices.

- Sequential traversal versus local block scans with carry correction up to the first reset in each block.
- Associative composition of summaries recording whether a reset occurred and the modular sum since the last reset, or the whole block sum if none occurred.
- Block size, interleaved independent blocks, carry calculation and tail handling.
- Fused or separate summary, scan and correction passes.
- Index forms, unrolling, branch structure, specialised no-reset and all-reset paths, and static or dynamic selection.
- Fresh output versus safe reuse, initial reservation and temporary summary storage.

Vary length, block boundaries, reset frequency, placement and clustering, wrapping values, ownership and spare capacity. Include large working sets. Exercise resets just before, at and after block boundaries, and partial blocks with and without resets.

### Smaller transfer case — Capped run-length encoding

Reuse the [Experiment 24 contract](experiments/24-typed-low-level/runs/Spec.lean) with ordered records and a positive runtime limit. Vary reservation, one-pass versus counting-pass construction, run extension, loop organisation and specialisation to short runs or limit one. Include misleading prefixes and [over-reserved callers](experiments/24-typed-low-level/callers.py) under both ownership modes. Keep capacity and detaches separate from the extensional theorem.

Identify which interfaces, proof mechanisms and measurement tools actually transfer. Charge task-specific changes. Distinguish existing verified encoders from work constructed here. Keep this exercise smaller than the primary campaign.

### Pilot and continuation decision

Before authoring infrastructure, open the cost ledger in §25.3 and declare preparation limits for investigator time, agent effort and host compute. Reserve the composition tests in §25.3 before tuning. Use disjoint calibration inputs and a small unrestricted agent search to challenge the competitive starter. Give that search the same public contract and toolchain. Archive its attempts and cost. Retain its best qualifying result as a pilot comparator. Give all scored workflows the same starter and ordinary lemmas.

Sample legal combinations by strategy and axis, including matched single-axis changes and combinations needed to measure interactions. Compare the same pilot cohort under two build arrangements.

- Independently compile and check candidates as in earlier experiments.
- Reuse compiled dependencies and try incremental or batched generation, checking and native compilation.

Measure cold setup, repeated work, batch latency, invalidation and the time each result first becomes usable. Check whether batching alters specialisation, linking or runtime. Offer each applicable arrangement to all arms. Keep clean external replay for final evidence.

Set a practical equivalence margin and noise controls before inspecting pilot rankings. Continue with the primary space only if the pilot demonstrates all of the following.

- At least three implementation strategies survive lowering with distinct traversal, storage or control decisions.
- Different strategies are competitive in different regimes, and at least one family result is competitive with the unrestricted calibration result under the same objective.
- At least one interaction survives paired confirmation. For example, measure the effect of unrolling with and without block decomposition using all four combinations.
- At least one equivalence proof involves a substantive invariant. A substantial share of further legal variants can be instantiated without new proof authoring. Set and record the required share before the pilot.
- Measured generation, checking, build and timing rates support a substantially denser campaign than Experiment 22 within the declared budget.

Aim for 100–300 distinct optimised linked computations in the primary space. Expand towards 1,000 only if pilot measurements justify the marginal cost and show additional strategic or competitive diversity. Count diversity as in §25.6. If scan is flat, try bitmap intersection with cardinality or a richer compaction and reduction problem within the preparation budget. Retain failed pilots and stop if no useful space emerges. Report the findings as conditional on selecting a space with demonstrated trade-offs.

Freeze the specification, starter, candidate grammar and legality conditions, build arrangements, backend, checker, budgets, checkpoints, objectives, evaluation rules and workload splits before scoring. Assign separate material for calibration, development, held-out combinations, search training, independent confirmation and final evaluation. Withhold later requests and reserve observations from participants. Keep the full sweep and its ranking inaccessible to live search.

## 25.3 — Construct and cost reusable evidence

Use ordinary Lean definitions, static parameters, composable equivalence lemmas or a small implementation description with a proved interpretation. Choose the simplest mechanism that works. A general theorem over a family is legitimate. Record applicability conditions, the executable definition produced, how conditions are discharged, interactions with other choices and any resource assumptions.

Retain an inspectable manifest linking each configuration to the exact generated definitions, proofs, imports, flags and linked worker. A proof about an interpreter requires a checked connection to emitted source. Check actual specialisation in generated C and linked code, including residual dispatch. Keep the generator and outputs ordinarily buildable outside the search harness.

Separate executable definitions from evidence modules where practical so every proof route can target the same binary. Check the public theorem, declaration origins, dependencies and permitted axioms in a clean environment. Reject admitted obligations and proofs about a different worker. Record when a family theorem already covers an exact definition and what further work is needed to establish the binding. A tested implementation earns verified status only after that connection is checked.

### Test composition on unseen combinations

Before developing the proofs, reserve combinations of transformations whose constituents will each be exercised in development. Hold back entire interactions, such as block decomposition with a different carry rule and storage reuse. Include matched changes of parameters alone as controls. Keep these combinations out of pilot tuning and proof development. Freeze the component library before releasing them.

First try the existing generator and proofs unchanged. Then allow repairs under a separate budget. Record the first outcome for every reserved combination.

| Outcome | Evidence to retain |
| --- | --- |
| Works immediately | Exact instance and automatically discharged conditions |
| Needs new side conditions | Missing facts and work to establish them |
| Needs new proof work | Additional lemma, invariant, automation or interface change |
| Incompatible | Specific conflicting assumptions and a witness or justification |
| Unresolved | Timeout, tool failure or missing evidence |

Report outcomes by number and kind of transformations composed, controlling for strategy where possible. Separate invalid configurations from valid ones the library failed to cover. Compare proof authoring, checking, dependency growth and repairs with parameter-only variants. Record whether a repair invalidates earlier proofs. Charge repairs before crediting any later use. Keep the original frozen coverage visible.

### Cost ledger

Measure construction from the first design attempt. Log start and end times for investigator work, agent sessions and tool runs, including unsuccessful designs and discarded pilots. Retain prompts, outputs, cached and uncached inference counts where available, CPU time, concurrency, wall time and dependencies between steps. Separate active authoring from waiting where observable. Do not infer checkpoint token counts from whole-turn totals.

| Cost | Charge |
| --- | --- |
| Common study preparation | Specification, common reference, harness, independent evaluator and calibration |
| Executable generation | Candidate grammar, implementations, legality checks and build automation |
| Proof infrastructure | Invariants, library design, automation, checking and composition repairs |
| Recurring work | Generation, condition discharge, proof attempts, builds, timing, selection and replay |
| Change and extension | New measurements, interface changes, proof repairs and fallback work |

In matched comparisons share identical generation and measurement work. In end-to-end comparisons charge each workflow the infrastructure it would need, once per campaign. Record joint costs where proof and generator work cannot be separated. Distinguish the cost of conducting the study from the cost of using each method. Report cold-start and marginal reuse accounts, identifying inherited material and unavailable historical costs. If construction expenditure is missing, give bounds where justified and leave all-in payback unresolved.

Keep wall time, compute and inference separate. Predeclare the limiting budgets and any conversion used for a combined comparison. Show quality at matched budgets and cumulative expenditure for equal deliveries. Include completion coverage so that abandoning expensive obligations cannot manufacture savings.

## 25.4 — Matched comparison of proof costs

Freeze a universe U of executable definitions. Keep legality conditions, ordinary lemmas, public tests, candidate order, binaries and measurements identical. Draw a stratified direct-proof cohort targeting 30–50 distinct workers, spanning strategies, simple parameter changes, compositions, tails and delicate side conditions. Predeclare further batches and stop rules. Report family coverage of all U separately. Restrict matched conclusions to candidates actually attempted by the compared routes.

Cross the source of evidence with when it is applied.

| Evidence | Every candidate | Selected candidates only |
| --- | --- | --- |
| Individual proof work | **I** proves each definition in stream order | **T** tests the stream and proves nominations individually |
| Reusable family evidence | **F** checks the binding for every generated definition | **L** checks bindings on demand for nominations |

F and L each incur the same family construction cost in their cold-start account. L may defer only work the toolchain genuinely permits deferring. If a checked theorem and verified generator already establish every binding, demonstrate that on the pilot and merge F and L when they have the same obligations and indistinguishable marginal costs. Record the result.

I and T can reuse their own previous proofs, automate repeated obligations or discover a general theorem. Withhold the newly constructed family evidence from them. If they reconstruct it, record when, charge the work and report both assigned policy and actual mechanism. Keep proof histories separate across arms. Freeze executable definitions throughout this diagnostic. Any repair changing executable code belongs in the end-to-end comparison and requires new measurements.

Run two comparisons on the same stream.

1. **All candidates.** Compare I with F for cumulative verified coverage, setup and marginal cost. Record time and available inference data at the first, tenth, fiftieth and subsequent distinct verified workers when reached.
2. **Common shortlists.** Freeze nested nominations from training data alone, for example 1, 5, 20 and all eligible shortlisted workers. Give T and L the same requests in the same order. Compare T with L for reuse, F with L for eager versus lazy checking, and I with T for individual proof scheduling. Include the cost of previously certified candidates and credit reuse only once. Include every nomination needed for a matched comparison in the direct-proof budget or mark the comparison incomplete.

Record the first time each exact implementation becomes available as verified, rejected nominations, proof failures, timeouts, unsupported cases and fallback work. Never count the unproved tested pool as verified. Report observed crossover points, their variation with ordering and whether the advantage persists. Do not extrapolate a break-even point beyond measured work.

## 25.5 — Sequential delivery under changing objectives

This is the primary end-to-end comparison. Use fresh runs independent of the matched proof exercise. Each workflow retains its own implementations, measurements, automation and proofs across the entire sequence. Do not import the matched study's individual solutions or reveal the full sweep.

| Workflow | Search and verification |
| --- | --- |
| A · unrestricted agent | Invent any source implementation, automate exploration and choose eager or selective verification |
| B · dense search, selective individual proofs | Explore U with the executable generator and certify selections as in T |
| C · dense search, eager family proofs | Use the same generator and check evidence as in F |
| D · dense search, lazy family proofs | Use the same generator and certify selections as in L, if distinct from C |

Give A the same specification, competitive starter, ordinary lemmas, public tests, compiler tools, measurement access and total resource allowances. Charge its own automation. Give the dense workflows the same initially fixed enumeration or sampling policy, training seed and measurement stream per block. Reveal results only as each workflow incurs the work. If measurements are physically shared, charge the same observed cost to each consumer and distinguish replay from independent live runs.

Use at least three independent agent blocks where feasible. Pair comparisons within task, block and request. The campaign is the replication unit. Sequential requests, repeated timings and deterministic reruns of a sweep are dependent observations. Predeclare short and longer budgets after the pilot, including a practical host-time ceiling and equal concurrency. Include infrastructure construction in the cold-start clock even if it consumes a whole early checkpoint. Report marginal runs separately.

### Reveal one delivery decision at a time

Freeze the complete sequence, objective weights, hard limits, competitive references, practical margins and request-specific training and reserve inputs before the first scored search. Reveal only the current request and its training material. Use the following sequence for scan unless the pilot documents a reason to change it.

| Request | Decision |
| --- | --- |
| 1 | Maximise steady-state throughput on large arrays |
| 2 | Minimise latency on short arrays |
| 3 | Optimise a low-reset workload |
| 4 | Optimise frequent and clustered resets |
| 5 | Meet a tight temporary storage limit while maximising throughput |
| 6 | Meet a linked code-size limit while maximising throughput |
| 7 | Adapt to a changed mix of unique and retained inputs |

For the smaller encoding exercise include a throughput request and a changed capacity or caller requirement. Define what each resource limit measures, how unknowns are scored and what information permits static selection. If runtime selection is needed, measure its dispatch and the entire deployed portfolio against the same limits.

At each reveal, first nominate from the existing verified portfolio before doing new work. Permit reuse, reselection, fresh measurement, new proofs, repairs or further search within the frozen allowance. Log the incremental cost of each action. Freeze nominations at checkpoints using training information alone. If verification fails before the deadline, allow a previously verified fallback. Score the actual submission on reserve without retrospective substitution. Keep reserve feedback sealed until the campaign ends.

Count a competitive delivery only when the nominated implementation has checked evidence for the current contract by the deadline, passes independent evaluation, meets all hard limits and falls within the frozen margin of the request's competitive reference or beats it. Record a feasible but slower result separately from a missing or invalid delivery. Charge missed deadlines the full allowance for time-to-delivery comparisons. Show how often the common starter alone qualifies, and how many requests each workflow improves beyond that margin.

Report cumulative cost and the number of competitive verified deliveries after every request. Compare the first request with the complete history. Show time to a verified improvement over the competitive reference, best tested and verified quality separately, portfolio size, new certifications needed, missed deadlines and costs of unsuccessful work. Compare quality both at equal total expenditure and at equal numbers of distinct measurements. If B can reuse a few winners as effectively as C or D for less total work, that is evidence against the practical hypothesis here.

### Equal opportunity to extend the space

Reserve the same fixed fraction of each workflow's budget for a final adaptive phase. Record the last result before releasing that allowance. Let every arm change search policy, extend the generator or leave U entirely. Use the same information and independent evaluation rules. Score the change separately from the fixed-policy comparison.

Classify improvements as further search inside U, a new transformation, an algorithm change or replacement of the family. Track proof reuse, new obligations, repairs, automation and remeasurement. Include failed extensions. This tests whether the infrastructure helps incorporate an idea its author did not anticipate.

## 25.6 — Characterise the implementation space

Use a bounded systematic sweep of U or the shared measured pool. Retain configuration ancestry, legality decisions, compile failures, residual dynamic choices and build costs. Report diversity at six levels.

| Level | Counting rule |
| --- | --- |
| Legal configurations | Tuples satisfying the frozen grammar and side conditions |
| Executable definitions | Distinct generated computations after removing proof-only and naming differences |
| Linked computations | Distinct normalised reachable native computations |
| Implementation strategies | Predeclared algorithm, traversal, control and storage choices that survive lowering |
| Competitive implementations | Eligible workers within the practical margin of a confirmed best result for at least one objective |
| Independently useful implementations | Removing the worker or interchangeable group loses a feasible delivery or worsens the best available result beyond the margin |

Improve the [Experiment 22 fingerprint](experiments/22-verified-optimisation-search/workers.py) before counting density. Start from the timed entry point, include reachable specialised and imported helpers and relevant constants, exclude unused definitions and normalise local names and relocation noise. Preserve original binaries and symbol maps. Test the rule on renamed workers, unused helpers and changed callees. Inspect ambiguous indirect calls and near winners manually. Report uncertain groupings and sensitivity to the grouping rule. A matching fingerprint is an empirical grouping, not a proof of equivalence.

Measure workload classes, including tails, reset structure, ownership, caller capacity and process history. Warm up inside the measured process, vary class order, shuffle paired repetitions, control sibling activity and check placement sensitivity. Separate fresh-process and steady-state results. Inspect actual linked code and record capacity, detaches, temporary allocation and copying proxies where meaningful.

Analyse distributions, Pareto frontiers, matched factor changes and interactions. Identify axes that collapse or have no measurable value. Independently confirm near winners and objective-specific trade-offs before counting useful alternatives. Treat the best observed result in U as a descriptive bounded reference, unavailable to search. For a sampled universe, limit claims to the measured subset.

Compare random, stratified, greedy and systematic orders at equal measurement counts. Replay only where the required observations exist. Plot how quickly the measured performance range saturates and how many objective-specific improvements remain undiscovered. Attribute this comparison to search policy.

### Bounded knowledge-transfer exercise

After the main study, give fresh agents the same new workload decision and equal budgets. Give both groups a small portfolio of competitive implementations, proofs and explanations. Give one group the full training landscape as well. Keep new evaluation results hidden and charge reading and query costs.

Ask each group to identify an interaction, nominate a competitive implementation, predict an unproductive region and suggest one extension outside U. Check predictions against withheld measurements. Test an extension within the allowance or mark it unevaluated. Compare time, new experiments and verified delivery quality. This isolates the additional value of retaining dense measurements.

## 25.7 — Conditional constraint discovery

Proceed only if the sweep exposes recurring costly regions. Before discovery, split by whole transformation combinations or implementation families and hold out workload classes and generators. Keep the validation partition out of discovery packets and freeze predictions before opening it. If the investigators have already inspected that partition, collect a fresh holdout or label the analysis exploratory.

Distinguish semantic preconditions, externally required resource limits and empirical performance heuristics. Express a small number of consequential properties where they can be checked before expensive generation. Record how each propagates through transformations and what assumptions connect any resource model to executable behaviour. Include the caller counterexamples from Experiment 24 where applicable.

Compare the same search policy with no pruning, advisory ranking and hard pruning. Use hard exclusion for genuine requirements or clearly labelled experimental heuristics. Count discovery and checking overhead, work saved, missed violations, valid alternatives excluded and best eligible performance lost. Keep unknowns visible. Confirm promising and excluded configurations independently. Test transfer on a held-out combination family or related computation before claiming reuse. Skip this stage if the data offer no worthwhile rule.

## 25.8 — Interpretation and deliverables

Report separate conclusions about proof cost, search utility and cumulative delivery. Support for the practical hypothesis requires competitive implementations and an observed benefit at the scale studied. This could be recovery of actual setup costs for comparable deliveries or better verified results at matched total expenditure. State whether the benefit depends on certifying every worker, repeated changes of objective, proof complexity or successful composition. Identify where selective proof wins and where results remain unresolved.

Retain the following under `experiments/25-verified-exploration/`.

- Protocol, pilot decisions and failures, frozen grammar and splits, sealed request schedule, toolchain and starter identities.
- Generator, transformation proofs, exact executable bindings, held-out composition outcomes and repair history.
- Prompts, assignments, candidate ancestry, attempts, checkpoints, build comparisons and construction and recurring cost ledgers.
- Fingerprint controls, representative generated C, IR and assembly, workload observations, resource measurements, independent checks and reproduction instructions.
- Matched proof costs, cumulative delivery and quality curves, six diversity counts, confirmed trade-offs, extension results and any transfer or pruning findings.

End with a practical recommendation. Identify when to invest in eager or lazy verified generation, when to explore with tests and certify a few winners, when to use a hybrid, and when the implementation space does not warrant dense search.
