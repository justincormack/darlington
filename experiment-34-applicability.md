# Experiment 34 — The economics of applicability

**When does it pay to automate finding and justifying an optimisation?**

Measure two outcomes cumulatively as applications and edits accumulate.

1. **Cost at fixed delivery.** What is the cheapest way to deliver the same set of checked, useful optimisations?
2. **Benefit at fixed budget.** How much verified performance improvement does each approach deliver at the same engineering and computational budgets?

Estimate the costs of the particular mechanisms tested here. Estimating the share of total optimisation time that production compilers spend on applicability would require a separate study.

[Experiment 26](experiments/26-diversity-density/report.md) found that agents made useful structural and local improvements that a bounded tuner missed. Cheap compiler optimisation was not a reliable predictor of further refinement potential. [Experiment 28](experiments/28-compiler-decomposition/report.md) found that explicit implementation choices can still need compiler-driven abstraction elimination. [Experiment 33](experiments/33-predictable-lowering/report.md) showed that flat typed IR could realise selected strategies with little middle-end work, but maintaining that IR manually was more costly and did not reduce verification effort. [Experiment 32](experiments/32-vector-semantics/report.md) showed the difficulty of generalising a machine-level argument across independently invented state representations.

Ian Barber's [Why doesn't the compiler do that?](https://ianbarber.blog/2026/12/26/why-doesnt-the-compiler-do-that/) describes a related distinction: the cost of turning an application-specific improvement into a reusable compiler optimisation. [KCert](https://arxiv.org/abs/2612.18795) is a relevant alternative paradigm: agents select verified transformations and their applicability is checked. We want to determine when it is worth going beyond direct implementation to a transformation library, and when it is worth giving such a library an automatic discovery mechanism.

The hypothesis is that an explicit transformation with a cheap checked precondition may capture much of the benefit of a general optimisation pass, without requiring automatic recognition of opportunities throughout arbitrary code. It is not a hypothesis that automatic analysis is always expensive, or that agents should redo discovery and proof on every build.

## 34.1 — Distinguish the activities

Do not conflate:
1. **Discover the improvement:** identify a useful alternative implementation.
2. **Generalise it:** define the transformation and a useful domain of validity; construct and check its correctness argument.
3. **Locate and describe an application:** identify a program region, the transformation to apply, and relevant values or interface properties.
4. **Establish applicability:** obtain evidence that the required preconditions hold for that application. This may involve proof, static analysis, types, a checked witness, a boundary guard plus fallback, or a trusted assumption (labelled accordingly).
5. **Check and apply:** mechanically validate the evidence, generate the desired implementation, and connect the evidence to the executable where required.
6. **Determine profitability:** decide whether the legal transformation is useful for this workload and target. Include preparation, dispatch and fallback costs.
7. **Revalidate:** detect changes to the program, caller, target or assumptions and update only the affected decision/evidence if possible.

A useful abstract interface is

```
apply(region, transformation, applicability_evidence)
   -> implementation, checked_correctness_evidence
```

An automatic pass might have to discover the region, transformation and evidence. An explicitly invoked pass need only consume them, though provision of the evidence may itself cost substantial effort. Both can use the same transformation, theorem and checker. Nothing here precludes automating a commonly useful step, caching decisions, using compiler analyses as tools, or running the ordinary optimising backend.

**Questions that explain those outcomes**
- What are the incremental costs of explicit invocation, automatic candidate recognition, and automatic applicability discharge, holding the transformation and claim fixed?
- At what observed reuse frequency, distribution of opportunities and code evolution does reuse pay back its construction?
- Can application-specific evidence or a limited reusable rule outperform a global discovery pass in quality, maintenance effort or recurring work?
- Which facts already exist in the source or interface, which must be discovered, and which are actually worth discovering automatically?
- Can we cheaply avoid unnecessary work on inapplicable or unprofitable sites without discarding worthwhile applications?

## 34.2 — Choose transformations with real applicability conditions

Pilot all three changes below on development examples only. Before the pilot, set a common effort cap per case, a material performance margin and a repeatability criterion. Keep each change small enough to compare the same implementation across evidence routes.

### A. Packed stable compaction with a full-width output store

Start with the [strict packed worker from Experiment 29](experiments/29-portable-verification/compact/report.md). Replace only the masked store of retained words with a full-width store at the current output position. Hold the permutation table, lane order, predicate, modular sum, progress and scalar tail fixed. Reuse the table theorem and check the additional obligations for this change.

For example, if `c` words have been committed after consuming `i`, then `c ≤ i` and `i + 4 ≤ n` put a four-word store within an output view of length `n`. Check the actual view offset, permission to write every lane, and interference with unread input. Four rejected words with a protected suffix can separate permission from capacity. Distinguish an unknown extent from a demonstrated shortfall. Where the language and interface permit overlap, include both safe overlap and a store that clobbers a future read. Keep the original worker valid in every negative example.

Vary input length, density and predictability on legal calls. Score any guarded fallback as a separate transformation.

### B. Sparse snapshot reads to current-value reads

Reuse the [Experiment 02 kernels and theorem](experiments/02-property-driven-updates/report.md). Change where the update reads each old value, keeping the schedule, operation and invalid-input behaviour fixed. Distinct in-bounds indices suffice for equality. Include a repeated increment that changes the result, an invalid suffix, schedules guaranteed by construction, and equivalent schedules whose guarantees need a producer proof. Where validation is required, preserve rejection before any update.

Vary unique ownership and genuine snapshot retention independently of distinctness. Ownership affects copy avoidance. Vary array size, update count and distribution to measure its value. Charge producer changes, validation, copying and destruction in the complete caller, using [Experiment 03](experiments/03-static-selection/report.md) as a static-selection control.

### C. Bounded reservation

Change only the initial reservation of the capped run-length encoder from 32 to 64. [Experiment 24](experiments/24-typed-low-level/report.md) observed 224 capacity violations in 960 calls with 64 slots. Its timing ratio against 32 slots went from 0.879 on the first pass to 0.995 on the third. Reassess performance on the legal subset.

Under the [growth model](experiments/24-typed-low-level/Bounds.lean) with exclusive consumption after the first push, capacity is at most `max(64, 2*r)` for `r` records. Thus `r ≥ 11` suffices for the `3*r + 32` contract. Test both sides of the boundary. A positive run limit and input length can establish a lower bound on records before encoding. Include misleading prefixes and check runtime assumptions independently. Returning an inherited buffer would require a different rule.

### Selection and controls

Select **two primary transformations** with different evidence requirements. Each must admit independently varied program shapes and legality, a checkable claim, and an executable comparison. Require a useful caller relationship and a reproducible material change in the benefit of a legal rewrite across workloads in at least one selected case. Prefer compaction and sparse updates when multiple pairs qualify. If no pair qualifies, publish the failed criteria and revise the pilot before freezing the main study. Keep all three pilot results.

Include a simple integer identity or wrapping reduction with a mechanically decidable condition and an ordinary optimising compiler control. Check whether inexpensive conventional analysis already gives the desired result.

Use Lean for precise functional contracts and checked preconditions, with executable Lean or Rust and native oracle/guard checks as appropriate. Prefer the smallest common semantic representation in which a direct rewrite and a reusable checked transformation can be compared. Use a bounded typed model or ordinary code plus an exact correspondence check rather than build a general-purpose compiler. For a Rust model, separate model theorems, source-to-model correspondence, native tests and checked machine properties. Report the strongest *common* correctness claim across routes, and stronger ones separately.

## 34.3 — Freeze a corpus that tests discovery, not only successful applications

A corpus containing only cases known to benefit from the transformation cannot answer the main question. Construct independent sites or small modules with the same external contract and varied program shapes. Include multiple eligible sites in one module and many ordinary unrelated sites, to measure the cost of *finding* opportunities and the amount of work on programs that do not need the transformation. Retain prior known counterexamples but commission some fresh implementations from independent agents without prescribing the transformation's syntactic shape.

Within the corpus, construct matched families with the same loop and vary the caller, producer or interface. Keep the public inputs to each route identical apart from the intervention being tested. Include these contrasts across the two cases.

| Case | Independent finding | Evidence available to the implementation |
| --- | --- | --- |
| Explicit | Required property holds | Interface guarantee |
| Local | Same property holds | Local deduction |
| Across calls | Same property holds | Producer or interprocedural reasoning |
| Hidden | Same property holds in the actual caller | Exposing it requires a new argument, proof or interface change |
| Violated | Rewrite breaks the contract | Concrete counterexample |
| Beyond the rule | Rewrite is legal | A sufficient condition of the registered theorem fails, with a separate justification of legality |

Register the supported program shapes and sufficient conditions before scoring. For each binding (region, transformation, operands and caller), record separately the semantic and resource verdicts, structural scope, truth of the rule premises, facts exposed to the route, and eventual proof outcome. Independently review legality, scope and premises using proofs, witnesses or counterexamples. Log the exposed facts and proof outcome separately for each route. Keep unknowns explicit. A failed sufficient condition alone establishes no violation. A test suite cannot establish a universal precondition.

For example, a caller that guarantees all lanes are retained may admit the full-width store even under a strict suffix policy. A rule requiring blanket permission for speculative writes could miss that case. Include valid unfamiliar shapes, syntactic lookalikes, unrelated code and sites with different profitability across workloads. Count matched variants as one family for transfer and keep the whole family on one side of the development split.

Use an independent native measurement sweep to establish which legal applications are beneficial at specified workloads and resource limits. Its results are hidden until scoring. A compiler's cost model, source code resemblance and a successful legality check are not profitability ground truth.

Freeze construction/development examples, same-family modifications, held-out independent families and changed caller/workload scenarios before authoring recognisers or selecting policies. Hold back negative controls. Aim for a manageable core of 20–40 sites across both cases, with a balanced set of matching, nonmatching, valid, invalid and ambiguous examples; use larger synthetic portfolios (tens to hundreds of irrelevant or near-match sites) for scaling measurements. Synthetic duplications of the same code are fine for measuring traversal overhead but not independent evidence of generalisation. Include sparse and dense incidence of profitable opportunities and modules with no opportunities. Adjust the counts to the pilot, publish the freeze and preserve failed pilots.

## 34.4 — Isolate the automatic applicability cost

Build one shared transformation and checked legality interface per primary case. The mathematical theorem should describe the actual transformation on the declared domain and the needed evidence, rather than only a postulated property of a parameterised family. Bind proof/certificate, transformation identity, source region/model and assumptions to the generated code. Require reproducible source, build and native checks. Retain the exact implementation decisions rather than relying on the optimiser to realise a vague hint.

### Mandatory factorial comparison

Hold the rewrite, checked claim, generated worker for each accepted binding, ordinary backend and workload fixed. Vary two inputs independently.

| How the application is located | Checked evidence supplied | Evidence inferred automatically |
| --- | --- | --- |
| Exact region, transformation and bindings supplied | K · check and apply | P · infer, check and apply |
| Search an unmarked module | M · match, retrieve evidence, check and apply | G · match, infer, check and apply |

Use one matcher for M/G and one inference procedure for P/G. All four use the same checker and generator. K is the lower bound given the answers. M may look up a witness only **after** recording a candidate binding. Hide witness indexes, annotations added for evaluation, revealing names and other location clues from the matcher. Allow ordinary program facts equally. On negative or unresolved candidates, record the cost of a missing witness or refusal. Never supply an invented positive witness. Test deliberately corrupt witnesses separately.

Keep **N** as a separate evidence-production comparison. Given the same named binding as P, an agent obtains or constructs the missing facts and submits them to the checker. Compare N with P, including failed attempts and requests to change callers. Charge the cost of producing supplied locations and witnesses in end-to-end accounts.

### Two measurements

1. **Controlled replay.** Independently freeze an ordered manifest of bindings, including near matches, refusals and expensive failures. Time recognition separately against the manifest without exposing it to the matcher. Replay the identical manifest through evidence retrieval or inference and checking, even for bindings the matcher missed. Compare generation on common accepted bindings and verify worker identities. Report pass-disabled and traversal-only baselines, then marginal costs with existing analyses available and the cost of obtaining those analyses from cold.
2. **End-to-end delivery.** Run each route with its actual nominations, early exits, caches and failures. Use independent nominations for the named routes, including the cost of finding them (§34.5). Keep replay caches separate. Supply no corrective replay. Report total work, candidate counts, false nominations, missed opportunities and useful deliveries. Compare M with K and G with P for discovery, P with K and G with M for inference, and report how the differences interact. Use the replay to explain differences in work performed. A route can finish sooner simply by missing expensive sites.

If matching and inference share work that cannot be separated, report the combined cost and the limit on attribution.

Give each route access to the same existing analyses, module contracts and cached source facts. Charge any work to establish a new interface fact or modify a caller. If automatic discovery cannot infer a fact but can ask for it, retain this as a separately measured hybrid, including the escalation cost.

Implement the automatic mechanism over the declared common language/IR subset. It need not search arbitrary Rust or all LLVM IR. Compare a simple narrow matcher plus sufficient condition with a more flexible matcher/analysis if there is a demonstrated need. Record time spent building and reviewing the matcher, rule domain, extraction, cross-boundary analysis and proof-producing/discharging machinery. Do not claim that a pass must support all possible programs to be useful. A compiler-style mechanism can be opportunistic, conservative and cached; permit cheap prefilters and early rejection. Explicit invocation can itself be implemented by a simple transformation API, macro or named source directive with mandatory success or a reported unmet obligation. Do not add a hidden matcher to the explicit route without charging it.

For each candidate record: recognised region, eligibility condition, source of each fact, conditions unknown/false, certificate status, actual generated worker, and whether the condition is tested, proved or trusted. Validate supplied evidence precisely. A lying caller declaration must not be accepted as a proof. If an unknown requires a runtime guard, include its failure path, semantic validity and performance. A runtime condition that is false sometimes can still be a *legal conditional optimisation* with a correct fallback; classify it independently of unconditional applicability.

### Correctness and negative controls

Include changed buffers/alias/lifetimes, wrong or stale supplied proof, a correct full-width store for one contract but not another, wrong prefix or tail, misleading reservation, omitted calls/incorrect bindings, and independently constructed valid unfamiliar shapes. Test the actual artefact, not only the checker's return. Use guarded native tests, independent functional oracle and external Lean rechecking; measure review effort where the correspondence remains manually trusted. A semantic proof about a model does not establish actual resource compliance unless the resource semantics and correspondence hold. Unknown is not a proof of applicability. Keep false accepts, correctly rejected invalid cases, missed valid regions and unknowns separate. A false accept invalidates that version's relevant claim; perform any repair outside the frozen evaluation and report it.

## 34.5 — Measure site selection and generalisation

### What does it cost to name an application?

Give fresh independent agents the same mixed modules, contracts, public training evidence and budget. Vary the information provided. Use a small balanced subset of held-out modules, including one with no worthwhile application. Keep the independent manifest, other sessions' work and reserve timings hidden.

| Information supplied | Work requested |
| --- | --- |
| Exact binding and transformation | Establish applicability and deliver the checked change (N) |
| Function and transformation | Locate the region and bind the operands first |
| Transformation library alone | Find and nominate applications in unmarked code |
| Same library plus an automatic shortlist | Review nominations, supply missing evidence and deliver useful changes |
| Ordinary tooling alone | Improve the program directly under the same contract |

Use the cheap matcher before proof search for the shortlist. Freeze its settings on development examples. Record omissions, false leads, inspection time and any opportunities the agent adds independently. Charge generation and review of the shortlist. For supplied bindings and functions, measure preparation on unmarked code and show both the conditional cost given that information and the cost including its provision.

Save initial nominations before proof work, then log revisions and time to checked delivery. Separate time spent locating sites, obtaining facts and judging profitability. Allow an empty nomination. Compare recognition and binding quality on common transformations. Score unrestricted improvements on delivered benefit and assurance even when they use a different strategy. Reuse compatible sessions in the workflow comparison below and charge each once.

### What does it cost to generalise?

The matched diagnostic holds a transformation fixed, so it does not establish whether constructing any reusable rule is worth doing. Run a separate construction/application study. Start from the same working reference, agreed mathematical properties, concrete improvement example and scope of tasks.

| Workflow | Allowed approach |
| --- | --- |
| D · direct implementation | Write/modify a particular implementation and establish its correctness. Reuse lemmas, proofs and code naturally; no prescribed architecture. |
| E · explicit transformation library | Develop a reusable transformation with a checked stated domain of applicability; agents explicitly invoke it and discharge its conditions. |
| A · automatic transformation library | Same goal and claims, plus automated candidate discovery and applicability checks over a declared domain. |
| C · ordinary compiler | Use the existing compiler and idiomatic or standard annotated source. Strong normally optimised output, not deliberately crippled compilation. |

C is a baseline on which the ordinary compiler may or may not apply the desired optimisation. All other arms may still use that compiler/backend. C with only native tests is a performance/control baseline, not a fully verified route by default; where comparable, require the same proof/claim or report its assurance separately. D may spontaneously build an E or A mechanism; preserve that work and account for actual behaviour, rather than forbidding reuse. E may request automatic proof generation for its named site; log what is automatic vs explicitly selected. A can use a simple conservative rule, and use human/agent selection for profitability in a secondary hybrid. Compare the actual workflows and opportunity coverage, not caricatures of a compiler or an agent.

Use a small number of independent construction blocks where practical, followed by independent application sessions. Hold out sites entirely when designing the transformation or rule. Give arms the same examples, contracts, ordinary tooling, benchmark access, budgets, independent evaluation and allowed common evidence. Supply a matched semantic theorem to all in one phase, charge its actual preparation once; in a separate cold comparison require each arm to build needed infrastructure starting from the shared reference. If proof and generator construction are inseparable, report joint costs rather than inventing a split. Any inherited earlier theorem or checker has a historical cost; report inherited vs fresh work and unknowns.

Measure time to first useful application, cumulative cost through several distinct applications, cross-family transfer, number/timing of rule extensions and independent audit. Reserve the same objective for all workflows, allow unmodified eligible fallback, and score frozen nominations at common deadlines. Use a bounded realistic initial and later budget, fixed after calibration. Do not make all routes construct elaborate tooling when the first case does not warrant it.

## 34.6 — Applicability discovery as recurring work

For the common matched mechanisms, measure:
- cost of scanning candidate regions, matching shapes and retrieving facts;
- cost of proving or inferring a sufficient condition, including failure/timeout;
- cost of checking a supplied certificate or fact;
- cost of transformation and normalisation/code generation, with compile/link cost separate;
- missed legal/profitable applications and unnecessary analysis/attempts at irrelevant or illegal sites;
- end-to-end checked delivery quality, including agent time to select and establish a site.

Use fixed sequences and multiple portfolio sizes/densities. Plot cost versus total inspected sites and versus number of actual transformations. Include builds with no applicable sites. Test cold and cached analysis/receipts. Allow both approaches to cache successful or negative results against the exact dependencies and premises; repeated unchanged code should not imply repeated analysis if nothing forces it. Account for cache construction, lookup and invalidation. A normal compiler can reuse existing incremental mechanisms; give it credit for measured savings. Measure unrelated modules/changes without imposing a deliberately inefficient full scan on automatic discovery.

Start equivalent deliveries from the same revision and replay the same edit history under three retention strategies.

| Retained artefact | Work to measure |
| --- | --- |
| Transformed source | Maintain the implementation and revalidate its evidence |
| Explicit invocation and certificate | Locate the intended binding again, recheck and regenerate as needed |
| Automatic rule | Invalidate affected results, rediscover and reapply as needed |

Include the following sequence, keeping unrelated dependencies unchanged where possible.

1. Rebuild unchanged with cold and warm caches, then edit an unrelated module.
2. Respell, move or extract a helper, then split or duplicate a computation. Include two similar regions with different caller contracts.
3. Withdraw a required fact at one caller. Confirm that a stale positive result cannot authorise the rewrite.
4. Establish a previously unavailable guarantee at another caller. Check that a cached refusal is reconsidered and the new opportunity becomes available.
5. Change only the workload. Check whether the proof survives while the preferred choice changes.
6. Introduce one new implementation family or target property.

Freeze the intended application identities across edits independently. Require a unique correct binding or an explicit report that the invocation needs attention. Distinguish applying a legal change to the wrong site from accepting an unsafe change. Record locator repair, proof invalidation, regenerated code, renewed analysis and remeasurement separately. Give credit for retaining valid work and charge manual maintenance, including changes to the transformed source.

## 34.7 — Legality is not profitability

Always include the unchanged implementation. On legal applications compare applying every opportunity, agent selection using public evidence, and a simple predeclared heuristic or profile rule. Add adaptive measurement only if the pilot identifies a specific uncertainty worth probing. Include preparation, runtime guards, dispatch and fallback costs. Preserve the independent contract checks for every choice.

Calibrate on development workloads and freeze policies, workload weights, materiality margins, uncertainty rules and class-level regression limits before reserve evaluation. Score by binding, caller, workload and target. Include identical-binary controls throughout. [Experiment 33](experiments/33-predictable-lowering/report.md) recorded five unresolved timing comparisons for byte-identical shared objects at one placement. Use paired shuffled measurements, independent seeds, placement and sibling controls, and separate warm and fresh-process results. Report ties within the margin separately from unresolved rankings.

Use an independent reserve sweep to identify promising legal choices. Confirm important differences, including the apparent best observed choice and frozen nominations, on fresh measurements without revising the policy. Report opportunity regret against the best confirmed eligible alternative where distinguishable. This is a bounded comparison. Measure each selected combination as a linked whole against the unchanged program on identical inputs. Individual speedups need not compose. Report text size, memory and class regressions alongside runtime.

For each confirmed missed benefit, record the earliest responsible stage and retain secondary causes where known.

1. Outside the declared shape or theorem domain.
2. Missed or incorrectly bound during recognition or nomination.
3. Evidence unavailable, inference failed or checking failed.
4. A legal opportunity was rejected on profitability grounds.
5. Generation or lowering failed to realise the intended implementation.

Keep inconclusive timing separate from confirmed losses. Report false accepts as correctness failures regardless of speed. Keep losses for the linked combination separate where attribution to a single site is unsupported.

## 34.8 — Economics and interpretation

### Primary comparisons

**Cost at fixed delivery.** Before route evaluation, the independent evaluator freezes a common target set of supported applications with reviewed evidence and confirmed material benefit over unchanged code. Keep the target list hidden from search sessions. Use a separate confirmation sample for final performance scoring. Require the same bindings, intended changes and assurance per revision. Record cumulative cost to complete the set at each checkpoint, including work on unsuccessful candidates. If a route falls short by its deadline, report coverage, remaining obligations and expenditure to date. Never rank partial delivery as cheaper completion. Report any separately timed assisted completion explicitly.

**Benefit at fixed budget.** Freeze common engineering and compute limits and intermediate deadlines after pilot calibration. At each deadline evaluate the latest frozen, checked portfolio on the independent workloads, with unchanged code where no eligible improvement was delivered. Report paired whole-program time saved against the unchanged baseline under the fixed workload mix, each class separately, and cumulative work through each application and edit. Report invalid submissions and assurance gaps separately. Allow different implementations here, including unrestricted direct changes.

Use the first comparison for routes pursuing identical applications and the second for broader workflow choices. Show tradeoffs when agent effort and machine costs rank the routes differently. Keep the evaluator's hidden scoring work separate from measurement or review needed to deliver a change.

### Cost records

Use explicit ledgers for:
- discovery of useful transformation and applicability conditions;
- generalisation, proof and independent review;
- explicit API and lowering/generator;
- candidate recogniser, inference and automatic proof/search mechanism;
- per-site explicit selection and supplied evidence work;
- per-site automatic detection/discharge, mechanical checking and application;
- compilation, tests, profitability evaluation;
- maintenance, cache/receipt revalidation, new assumptions or rule extensions.

Record elapsed active session/operation intervals, agent tokens when available, machine CPU/wall time and investigator/review effort separately. Do not convert unlike resources into monetary costs unless actual prices are available. Separate shared setup and independent study-only ground truth from route-specific work. Reuse charges count once across a genuine campaign; give a cold-start and inherited-infrastructure account. Show cost and useful verified/eligible delivery versus actual uses, not only per successful site. A site not applied may still have consumed discovery cost. Report observed crossovers and uncertainty; do not extrapolate a break-even based on an assumed constant marginal cost. Repeated synthetic calls cannot establish a lifetime payoff if maintenance or coverage failures dominate.

Report the incremental cost and benefit of E over D for generalisation, P over N for automatic evidence production, and both discovery contrasts in the factorial study. Compare explicit nomination, shortlist review and automatic discovery at equal budgets. Show how retention changes these comparisons over the edit history and how much benefit remains after selective application.

Possible results are that narrow explicit transforms work well, that automatic discovery is almost free and effective for common patterns, that generalisation is too costly at the observed reuse horizon, or that manual evidence production dominates all approaches. It may be best to keep a direct implementation, a domain-specific rule, or a general pass depending on the frequency, shape variation and cost of applicability. Evidence for one domain does not establish a universal optimum. Retain useful mechanisms without mandating their architecture in ordinary development.

## 34.9 — Deliverables

Report standalone pieces in order. Publish the pilot and freeze first, then the factorial replay. Check the common claim, binding identities, negative controls and stage accounting before running the nomination and end-to-end trials. Follow with the independent construction and maintenance comparisons. Preserve failed versions and publish any amended protocol before a fresh evaluation.

Under `experiments/34-applicability/` retain the pilot and frozen protocol, common specifications and exact claims, transformation and proof libraries, explicit API, automatic discovery/discharge tools, source/binary identities and candidate corpus with independent legality ground truth and reserve split, negative controls, agent/review logs, per-stage costs, raw performance results, maintenance and cache records, and reproduction instructions.

Retain the ordered replay manifest, actual nomination streams and shortlist, witness provenance, edit mappings and invalidations, identical-binary controls and independent confirmation measurements. Lead with cumulative cost at matched delivery and verified benefit at common deadlines. Report a matrix by phase, evidence route, site type and observed benefit. Include cumulative cost versus eligible deliveries, cost versus opportunity density/number of sites (cold and incremental), recognition/legality/unknown rates and profitability regret. Identify concrete examples where a named region, explicit caller fact or verified property saved work, and where automatic discovery found a useful opportunity an agent missed. Explain whether the dominant difficulty was recognising the pattern, establishing the property, constructing the reusable abstraction, validating the lowered executable or predicting profitability.

The result should tell us whether Darlington needs a library of *explicitly invocable checked transformations*, mechanisms for discovering their applicability automatically, both, or neither for the tested use cases. Do not build a general-purpose optimisation language to answer this question. Start with existing language, proof and compiler tooling and use a small explicit transformation interface if required.
