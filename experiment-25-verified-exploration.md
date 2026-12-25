# Experiment 25 — Verification as infrastructure for dense optimisation exploration

**Hypothesis: verification may be more valuable as infrastructure for generating and exploring implementations than as infrastructure for checking individual agent-written implementations.**

The aim is to test this, not to assume it. A proof that makes one implementation easier to maintain is a different proposition from a proof that permits a large class of implementations to be generated, combined, changed and evaluated at low marginal cost.

[Experiment 22](experiments/22-verified-optimisation-search/report.md) already showed that verified families can increase search coverage: 210 distinct measured workers across six family searches versus 79 across six individually verified searches. More exploration did not consistently produce better final choices. Selective verification and hybrid search were competitive. [Experiment 23](experiments/23-property-discovery/report.md) found that worked source and proof transferred better than property advice; discovered resource rules rarely fired. [Experiment 24](experiments/24-typed-low-level/report.md) exposed a resource failure outside the functional semantics of an otherwise verified implementation.

Do not repeat Experiment 22 with slightly longer agent deadlines. Move from a handful of independently authored alternatives to a dense, characterised space of interacting source transformations. Test the economics of generating correctness evidence, the usefulness of dense exploration, and whether the former materially enables the latter. A good result is not simply a large number of proven programs.

## 25.1 — Questions and falsifiable claims

1. **Generation.** Can we construct a reusable, checked transformation or implementation-family library that generates substantially different, executable Lean implementations together with their correctness evidence?
2. **Economics.** Does that library make verified exploration cheaper than individually proving the same implementations, after charging its construction? Does it compete with testing many candidates and verifying only shortlisted winners?
3. **Utility.** Does dense exploration reveal good implementation choices, interactions, or useful performance envelopes that ordinary agent optimisation misses at comparable cost? Does proof support contribute to this result, or would the same search be equally effective without it?
4. **Constraints.** Can the exploration reveal properties that rule out systematically undesirable alternatives? Where those properties can be expressed and justified, do they actually reduce the cost of a subsequent exploration without sacrificing worthwhile implementations?

The primary claim is about functional verification. Resource guarantees are a secondary investigation, not a prerequisite for delivering the main comparison. Do not equate a proof of functional equivalence with machine-code correctness or a performance guarantee.

## 25.2 — Select a genuinely interesting implementation space

Use Lean, the ordinary native pipeline and the external checking conventions of Experiments 20–24. Establish a small competitive baseline and an independently specified mathematical function. Keep the externally observable result, supported input range, arithmetic semantics, ownership obligations, and representation at the public interface fixed across candidates.

### Primary candidate: segmented inclusive prefix scan

Given an array of UInt64 words and an equally long array of reset flags, return the array of prefix sums modulo 2^64, resetting the running sum before adding the current word whenever its flag is set. The first element starts from zero irrespective of its flag. Empty input returns an empty array. Specify behaviour for unequal lengths explicitly (prefer an interface making this impossible). Preserve a required caller snapshot, where applicable. The obvious sequential reference is short, yet block decomposition, summaries, and combining blocks involve nontrivial invariants.

Investigate a subset of the following axes:

- Sequential scan versus blocked scan, with a local scan and carry propagation into the leading non-reset segment of each block.
- Derive a summary (whether a reset occurs and the modular sum since the last reset, or the whole block sum if none occurs) and compose summaries associatively.
- Different block sizes, groups of independent blocks and ways of computing and applying carry; avoid introducing parallel execution in the main comparison unless it is supported equally across workflows.
- Fused versus separate summary, scan and correction traversals where valid.
- Loop unrolling, index forms, branch structure, specialised no-reset and all-reset paths, and static versus dynamic choices.
- Fresh output versus safe reuse, and initial allocation strategy. Account for required snapshots and temporary summaries rather than silently changing caller obligations.

These are leads, not a required Cartesian product. Many combinations will be nonsensical or collapse under compilation. Use the pilot to identify this rather than force them into the study.

Vary lengths (including tails and block boundaries), reset frequency, placement and clustering of resets, input values (including wrapping), ownership and spare capacity. Include large working sets and both fresh-process and steady-state calls.

### Secondary/transfer candidate: capped run-length encoding

Reuse the functional contract and verified implementations from [Experiment 24](experiments/24-typed-low-level/report.md), with the exact ordered records and positive runtime run-length limit. This is a different algorithm with relevant resource constraints already understood.

Explore independent choices in allocation/reservation, one-pass versus counting-pass construction, run extension, loop organisation, short-run or limit-one specialisation, and where appropriate static versus dynamic selection. Include the misleading-prefix and oversized-caller counterexamples. Output capacity and detaches are separate objectives, not part of the extensional equality theorem.

If the primary pilot finds that the scan space is too flat or the secondary space too narrow, select a replacement before any scored work. Candidates include bitmap intersection plus cardinality or the earlier compaction-plus-reduction contract. Explain the choice and retain failed pilots. Prefer one substantial space and one smaller transfer exercise to several shallow benchmarks.

### Pilot and freeze

Aim initially for 100–300 distinct optimised linked workers per primary computation, with the option of expanding to around 1,000 when there is real diversity and low marginal cost. A target number of parameter tuples is meaningless if compiler output is identical. Use a fractional factorial or stratified sample before a larger sweep; include matched single-axis contrasts and plausible combinations.

Confirm that:
- Several axes survive lowering as genuinely different executable code.
- There are meaningful performance trade-offs or interactions above measurement noise.
- The family includes competitive implementations, not merely many weak variations of a baseline.
- At least some equivalence obligations are meaningful, rather than simple definitional equality of identical programs.
- The cost of generation, compilation and measurement allows a substantially denser campaign than Experiment 22.

Freeze the specification, common starting source, candidate grammar and legal combinations, backend, operation contracts, workload generators and splits, objective, budget schedules, checkpoints, practical equivalence margin, and independent evaluation before scoring. Keep the reserve results inaccessible to search. If the pilot cannot find a useful space within a declared preparation budget, report that instead of conducting an artificially large sweep.

## 25.3 — Build a small proof-producing transformation environment

Start with ordinary Lean libraries, not a new general language or compiler. The underlying idea is to make optimisation choices explicit and independently combinable, such that the correctness evidence follows the choices.

Possible approaches are a family of executable functions parameterised by static choices with a theorem covering the valid combinations; composable equivalence-preserving rewrites; or a small typed description of implementations with a proved interpretation and source generation. Choose the smallest adequate mechanism. A single general theorem is as legitimate as multiple rewrite lemmas; do not require a particular architecture.

For each transformation or choice, record:
- its applicability conditions and exact functional guarantee;
- the specific executable definition produced;
- how conditions are discharged and how proofs compose;
- which other choices it can interact with;
- any modelled resource consequences and the assumptions behind them.

For example, a block decomposition theorem may justify arbitrary positive block sizes and legal tail handling. Separate lemmas may justify summary composition or replacing the carry-correction implementation. Combine them to produce an executable specialisation with a checked theorem for the public contract.

Maintain a manifest identifying the exact generated Lean definitions, configuration, proof evidence, build flags and linked worker. Generation must not introduce an unproved translation between a verified model and another executable source. If metaprogramming emits specialised definitions, establish a checked equality/refinement for those definitions or use verified instantiation directly. Verify that the chosen constants actually specialise in generated C and native code; a family that leaves expensive generic dispatch is a different implementation.

Keep the resulting source inspectable, ordinarily buildable and editable outside the search harness. Do not require all candidates to be retained as source files if the manifest and generator reproduce them exactly.

Check proofs in a clean environment using the existing external theorem, dependency and axiom checks. Reject admitted obligations, untrusted oracle claims and proofs for a different implementation. An expensive proof checked once can be reused; subsequent evidence must still connect each candidate to it. Record proof checking and compilation separately; neither should be assumed to have zero marginal cost.

### Cost ledger

Separate:
- common setup (specification, generator of executable candidates, benchmark harness);
- proof-specific setup (invariants, proof design, checked transformation library);
- ongoing costs (generation, condition discharge, proof checking, builds and timings);
- application-specific extensions and proof repair.

Count all actual work, including failed infrastructure designs and agent tokens. If proof and generator construction are inseparable, report their joint cost and bound rather than invent an allocation. The matched comparison below can treat executable-generating code as shared; the end-to-end comparison must charge it to workflows that use it. Historical verified code may be reused, but identify it and show a cold-start and a marginal reuse ledger. Do not charge common work twice or treat new investigator-authored machinery as free.

## 25.4 — Matched comparison: isolate correctness economics from search

This is the core controlled comparison, distinct from Experiment 22's independent agents choosing different families.

Generate a frozen candidate universe U, with exactly the same executable definitions and legality conditions for all arms. Use the same candidate order, public tests, native binaries, build settings and available ordinary lemmas. Use a stratified cohort of at least 30–50 distinct workers for direct proof attempts if affordable, spanning simple changes, combinations, tails and delicate side conditions. Grow by predeclared batches if costs permit. Report misses and censoring, not just solved candidates. The family route should cover U, or explicitly record the unsupported part.

| Arm | How correctness is obtained |
| --- | --- |
| I · individual proofs | Establish the external theorem for each candidate separately. Agents may use ordinary lemmas and their earlier individual proofs; they do not receive the newly constructed family theorem or transformation certificates. |
| F · family proofs | Apply the checked family/transformation evidence to each exact candidate. Charge proof-specific construction, failed attempts, side-condition checks and replay. |
| T · tests and selective proof | Test and measure exactly the same generated candidates. Establish the external theorem only for nominated candidates using the individual-proof route. Include rejected nominations, proof failures, repairs and remeasurement. |

Allow I and T to notice repeated obligations, write proof automation or devise a general theorem themselves; do not artificially make direct proof expensive. If they reconstruct a family theorem, label and cost the transition as such, show both the initially assigned policy and actual mechanism, and treat this as evidence about what agents naturally do. In the strictly matched diagnostic, freeze the executable definitions and do not allow proof repair to change them; in the end-to-end search a repaired executable is a new candidate that must be measured again.

In the fixed-stream diagnostic, candidate generation and measuring are common. Report proof expenditures and the time at which the exact candidate would become available as verified. T is not a method for verifying all candidates: do not report its inexpensive tested pool as a verified pool. Compare F and T for the cost of certifying the same shortlisted set (e.g. 1, 5, 20 and all eligible nominated alternatives), and for the case where subsequent workloads require different choices.

Record:
- cumulative setup and marginal proof authoring/checking work;
- distinct candidates with checked functional evidence, including coverage of the varied axes;
- time/tokens to first, tenth, fiftieth verified distinct worker, and later checkpoints if reached;
- proportion of failed or timed-out obligations and causes;
- first observed crossover of cumulative costs, if any, with uncertainty;
- size and diversity of the set that is actually available to use, not just the number of legal configurations implied by a theorem.

Do not extrapolate a break-even point from an unmeasured constant marginal cost. Where no crossover occurs, say so.

## 25.5 — End-to-end comparison: does the extra exploration matter?

Make this a separate experiment with independent runs. Compare:

| Workflow | Freedom and gate |
| --- | --- |
| A · ordinary agent | A strong agent with the specification, competitive starter, tests, ordinary lemmas, and benchmark feedback can invent arbitrary source implementations, verify eagerly or selectively, and automate repetition. It need not stay in U. |
| B · dense, test then prove | The common executable generator, tests, timings and search space U, with no new family proofs supplied. Explore widely and prove only final selections; repair or fall back if proof fails. |
| C · dense, verified generation | Same executable generator and search space, with the family evidence. Only instances whose required evidence is checked are counted as verified; charge setup and certification. |

For B and C use the same initially fixed enumeration/sampling policy and, where possible, the same measurement stream and seed per block. That comparison isolates verification policy, including time lost or saved. If one arm can inspect more candidates because of its budget, retain the difference. In a separate secondary comparison allow search to adapt to measured results and let both extend the space; record the cost and correctness route of extensions. Do not conflate algorithmic search heuristics with proof benefits.

Give A comparable access to compute, ordinary source/compiler tooling and measurement. Charge any generator or automation it builds. Do not deliberately hamstring the ordinary agent, and do not compare a well-funded family author with a short agent session. Start from the same specification/starter and public workloads. For B/C report both marginal runs from the shared generator and the cold-start cost including the necessary generator/proof construction. Report the common preparation separately and amortise only across actual tasks performed.

Use at least three independent agent search blocks if feasible. Deterministic sweeps do not become independent replicates by changing session identifiers. Treat workload measurements as paired samples, not independent agent trials. Predeclare a practical time/compute budget after the pilot, e.g. a short budget comparable to previous studies and longer budgets allowing proof setup and hundreds of measured variants. A reasonable initial investigation is a few hours of bounded host time plus agent effort; increase only if pilot diversity justifies it. Record actual wall time, summed compute and agent tokens separately. Show quality curves with setup charged and at common numbers of distinct measurements.

### Outputs and scoring

Freeze nominations at checkpoints based on training evidence only. Require at least one final functionally verified candidate; allow an independently selectable portfolio for multiple predeclared workloads or target regimes (with the same selection information and dispatch costs for all arms). Retain the last qualifying implementation when a new nomination fails.

For each search measure:
- best **verified** performance against total expenditure, and tested performance separately;
- coverage of the speed/retained-space/code-size trade-off and held-out workload regimes;
- time to discover a verified improvement over a competitive fixed reference;
- cost of certifying a portfolio of alternatives, rather than a single globally best worker;
- ability to adapt to a new workload objective using the already generated artefacts, with all new measurement/proof costs charged;
- best measured performance anywhere in U as a descriptive bounded reference, not an oracle available during search.

When changing workload objectives, freeze the new objective before opening its measurements; use a separate reserve for scoring selections. Example: a low-reset versus highly reset-heavy stream, or tight retained capacity versus throughput. A new objective can justify previously uninteresting implementations. Report whether fresh optimisation/proof is actually necessary in the selective arm: its retained winners and proofs remain available too.

A result where C verifies hundreds of workers but B delivers equally good verified implementations or portfolios at lower all-in cost is evidence against the practical hypothesis in this setting. If all arms reach similar performance, quantify where the landscape saturates rather than claim an advantage from coverage alone.

## 25.6 — Dense exploration as an empirical study of the implementation space

For the main frozen universe, run a bounded, systematic exploration (or use the shared measured pool). Retain candidate ancestry/configuration and make the data useful, not just the winning source. Normalise or group duplicate executable workers using stated fingerprint rules. Record compile failures, collapsed variants, residual dynamic choices, build and measurement costs.

Measure performance by workload class (length, structure, ownership, caller behaviour, process history). Use a consistent clock boundary including dispatch and costs shifted to callers. Collect code size, retained capacity, detaches and temporary allocation/copy proxies where meaningful; distinguish counters from universal guarantees. Warm up inside the timed process, vary class order, randomise paired rounds, control host/sibling interference and check placement sensitivity. Keep fresh-process results separately if useful. Retest near winners and use a practical equivalence margin; do not treat tiny ranking changes as discoveries.

Analyse the space with simple methods first:
- distributions and Pareto frontiers by workload;
- matched factor changes and interactions, rather than just global correlations;
- dimensions that collapse or have no measurable value;
- distinct families of implementations that are competitive in different regimes;
- common mechanisms behind large failures and whether those mechanisms can be connected to source transformations;
- search coverage required to attain most of the observed best performance.

Compare random or stratified sampling, incremental/greedy improvement, and simple systematic exploration at equal measurement counts. Use repeated offline replay only where the full frozen measurements support it; avoid assuming unmeasured outcomes. This is a diagnostic of the value of **search**, not evidence specifically for verification.

## 25.7 — Can exploration discover useful constraints?

If the main study exposes costly, recurring undesirable regions, select a small number of candidate properties. Do not begin with a long list of investigator-designed rules. Candidate findings might concern repeated copying, unnecessary passes, output capacity, or conditions under which specialisation pays off.

Split by whole implementation families/transformation combinations, and hold out workload classes and input generators. Use discovery data only to formulate rules. Test predictions on held-out data. Report coverage, misses, false exclusions, uncertainty and the extent to which a rule is just a restatement of a performance measurement.

Distinguish:
- **semantic preconditions** that determine whether a transformation is correct;
- **hard resource constraints** that are externally required (and hence legitimately exclude alternatives);
- **empirical performance rules** that help prioritise search and may be wrong on other inputs or targets.

Where feasible, express a selected condition in the transformation interface, propagate it through composed transformations and check it before generating expensive native code. A proof about modelled resource use must state its allocation/ownership/lowering assumptions. Native traces can falsify a resource model but do not prove its correspondence. Use the caller counterexamples from Experiment 24 where applicable.

Compare the same search policy with no pruning, advisory ranking and hard pruning (hard only for genuine requirements or as an explicitly experimental heuristic). Record saved generation/build/measurement work, overhead of discovery/checking, best eligible performance lost, and false negative/positive exclusions. Use the known measured pool to estimate missed opportunities, with independent confirmation of promising or excluded configurations. Leave unclassified states unknown rather than assuming zero cost.

Run a small transfer exercise on a held-out combination family or related computation before claiming reusable properties. Count proof extensions and changes to interfaces. If no property has useful coverage, publish that result; do not force a rule to pass. If the dense search does not produce a useful landscape, skip this stage.

## 25.8 — Interpretation and deliverables

The hypothesis gets meaningful support if proof-generating infrastructure:
- appreciably reduces the measured marginal cost of producing **distinct, verified, useful** executable alternatives;
- recovers its actual setup investment at the observed scale, or demonstrably enables a better verified result/portfolio at matched total cost than eager individual proof and the strong selective-proof baseline;
- retains enough flexibility to explore material performance differences rather than only a restricted range of weak programs.

These are separate findings. A family library can have excellent proof coverage but no economic payoff; search can be useful without proofs; resource constraints can be valuable independently of proof-based generation. If the extra evidence is only useful when every candidate must be certified, state the application assumption explicitly. Do not claim that runtime performance or compilation speed improves merely because a reusable proof exists.

Retain under `experiments/25-verified-exploration/`:
- protocol, frozen candidate grammar/splits, starting specification and toolchain identities;
- source generator, transformation library, checked theorems and reproducible bindings from configurations to executable definitions;
- agent prompts, assignment, candidate/proof ancestry, all attempts, checkpoints and cost ledger;
- worker fingerprints, generated C/IR/assembly for representative cases, benchmark and resource data, independent replay and reproduction instructions;
- report with per-arm cumulative cost curves, quality-versus-cost curves, matched proof comparison, coverage/duplicate accounting, performance landscapes and any constraint discovery results.

The report should end with a practical decision: invest further in verified generation, use dense test-based exploration and certify the few winners, adopt a hybrid, or stop because the space does not warrant dense search. Identify what the proof system or representation would need to improve if it is the bottleneck. This experiment is about the improvement environment, not constructing a general-purpose superoptimiser or a new low-level language.
