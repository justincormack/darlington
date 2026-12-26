# Experiment 34 — The economics of applicability

**How much of the cost of compiler optimisation comes from making the compiler discover where a transformation applies, rather than expressing the desired transformation and checking that its conditions hold?**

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

**Primary questions:**
- What are the incremental costs of explicit invocation, automatic candidate recognition, and automatic applicability discharge, holding the transformation and claim fixed?
- At what observed reuse frequency, distribution of opportunities and code evolution does reuse pay back its construction?
- Can application-specific evidence or a limited reusable rule outperform a global discovery pass in quality, maintenance effort or recurring work?
- Which facts already exist in the source or interface, which must be discovered, and which are actually worth discovering automatically?
- Can we cheaply avoid unnecessary work on inapplicable or unprofitable sites without discarding worthwhile applications?

## 34.2 — Choose transformations with real applicability conditions

Prefer small but nontrivial cases from the prior experiments rather than designing a new general-purpose optimisation system. Use a bounded pilot to select **two primary transformations** with independently variable matching, validity and profitability. Include a small simple transformation as a control for the cases where automatic inference is easy. Suggested cases:

### A. Packed stable compaction with a full-width output store

Re-use the [ordered compaction and modular sum](experiments/29-portable-verification/report.md) and its known permutation theorem. The alternative packs retained words into a prefix of each group and stores a full-width vector at the current output position. It is functionally correct only with a valid table, lane order, progress bound, input tail and output contract. A caller may permit writes into uncommitted output slots or prohibit them. A store within the allocation is not necessarily within the set of permitted writes.

Vary caller capacity, aliasing, permitted writes, tail/offset and interface facts. Construct legal cases where the necessary output extent is evident from the type or allocation, cases needing a compositional relation between committed count and input progress, cases needing a caller certificate, and genuinely illegal cases (protected suffix, missing extent, overlapping storage). Guarded or masked variants are different transformations with different costs; do not quietly redefine what full-width stores do.

Separate legal but unprofitable cases (small input, sparse/dense or different predictability, tight code size) from illegal ones. Reuse the existing mathematical table argument. If machine-level correspondence is out of scope for a particular proof, keep the native claim and resource guard separate; do not count a proof of table contents as a proof of arbitrary compiled code.

### B. Conditional allocation/reuse or bounded reservation

Use capped run-length encoding or compaction from [Experiments 23–24](experiments/24-typed-low-level/report.md), with a concrete resource contract. The operation may reserve using an established bound on emitted records, or reuse a buffer only when incoming capacity/ownership facts suffice. Compare the *same chosen transformation* across evidence routes. Include the misleading-prefix order and over-reserved caller cases, and legitimate sharing/snapshot cases where a fresh copy is allowed.

For encoding, a positive count limit provides a mathematical lower bound on the number of records. It can justify a conservative reservation policy under a specified growth model. Returning an inherited backing allocation requires an independent capacity premise. A resource theorem over an abstract model is conditional on the model's correspondence to the executable; validate or expose this boundary, as in Experiment 24. Choose a transformation for which the applicability predicate is precise and checkable. Avoid repeating a broad experiment about Lean runtime semantics without isolating the applicability costs.

### Control and alternative

Try a simple exact integer identity or a wrapping-reduction transformation with a straightforward, mechanically decidable condition, and a standard compiler control. This tests whether an inexpensive conventional analysis already provides the desired benefit. For a more demanding second primary case, consider the delayed bit-plane count from Experiment 32: a transformation to postpone and combine reductions under explicit invariant/carry/width constraints. It requires independently specified semantics and may be too ambitious for the pilot; do not choose it merely to make the automatic route fail.

Use Lean for precise functional contracts and checked preconditions, with executable Lean or Rust and native oracle/guard checks as appropriate. One primary case should have a practically useful interface/caller relationship; one should have several independently valid program shapes for the same transformation. Prefer the smallest common semantic representation in which a direct rewrite and a reusable checked transformation can be compared. Use a bounded typed model or ordinary code plus an exact correspondence check rather than build a general-purpose compiler. For a Rust model, separate model theorems, source-to-model correspondence, native tests and checked machine properties. Report the strongest *common* correctness claim across routes, and stronger ones separately.

## 34.3 — Freeze a corpus that tests discovery, not only successful applications

A corpus containing only cases known to benefit from the transformation cannot answer the main question. Construct independent sites or small modules with the same external contract and varied program shapes. Include multiple eligible sites in one module and many ordinary unrelated sites, to measure the cost of *finding* opportunities and the amount of work on programs that do not need the transformation. Retain prior known counterexamples but commission some fresh implementations from independent agents without prescribing the transformation's syntactic shape.

Register the scope of the transformation before scoring. Separate:
- candidate regions that clearly match and have an explicit sufficient fact;
- matches requiring some analysis, conditional proof or cross-function property;
- semantically suitable but non-obvious program shapes;
- inappropriate regions that look similar syntactically;
- real matches with missing or false preconditions;
- legal but unprofitable applications, and profitable applications under different workload regimes;
- unrelated code on which a general pass should spend little or no effort.

Establish ground truth independently of the matcher and proof tool under test. For each site, specify what it means to be within the supported domain of the transformation, whether the precondition is genuinely established, and why. Use an independently reviewed proof/witness or counterexample for the legality labels. If applicability remains unknown, mark it unknown; a test suite cannot establish a universal precondition. Do not equate an unknown conservative refusal with an incorrect rejection. A semantically legal application might be outside the *declared* pattern or representation support; report recognition failure and scope limitation separately.

Use an independent native measurement sweep to establish which legal applications are beneficial at specified workloads and resource limits. Its results are hidden until scoring. A compiler's cost model, source code resemblance and a successful legality check are not profitability ground truth.

Freeze construction/development examples, same-family modifications, held-out independent families and changed caller/workload scenarios before authoring recognisers or selecting policies. Hold back negative controls. Aim for a manageable core of 20–40 sites across both cases, with a balanced set of matching, nonmatching, valid, invalid and ambiguous examples; use larger synthetic portfolios (tens to hundreds of irrelevant or near-match sites) for scaling measurements. Synthetic duplications of the same code are fine for measuring traversal overhead but not independent evidence of generalisation. Include sparse and dense incidence of profitable opportunities and modules with no opportunities. Adjust the counts to the pilot, publish the freeze and preserve failed pilots.

## 34.4 — Isolate the automatic applicability cost

Build one shared transformation and checked legality interface per primary case. The mathematical theorem should describe the actual transformation on the declared domain and the needed evidence, rather than only a postulated property of a parameterised family. Bind proof/certificate, transformation identity, source region/model and assumptions to the generated code. Require reproducible source, build and native checks. Retain the exact implementation decisions rather than relying on the optimiser to realise a vague hint.

In the primary diagnostic **hold the rewrite, checked claim, generated implementation, ordinary backend and workload constant**. Measure the following crossed mechanisms. Start with a fixed sequence of sites, not a quality-seeking search.

| Route | Region/transform selection | Applicability evidence |
| --- | --- | --- |
| K · known application (lower bound) | Exact region and transformation supplied | Checked facts/witness supplied by independent construction |
| N · named transformation | Explicit invocation identifies the region and requested transformation | Obtain or ask for the necessary evidence, check it |
| P · automatic proof/analysis at named site | Same explicit region and desired transformation | Infer/determine the needed preconditions automatically; check result |
| G · general discovery | Traverse/match candidate regions and choose applicable transformations | Same analysis/discharge and checker as P |

K measures cheap checking and generation once everything important is provided. Record and charge the external effort that prepared these answers if comparing end-to-end. N includes active agent/manual evidence production. P isolates automatic discharge from structural recognition; G adds automatic discovery. For additional diagnostic controls, provide the same program facts to all arms and separately vary whether the region is named (matching versus no matching) and whether a checked witness is available (validation versus generation). This allows a near-factorial comparison even if N and P use different evidence-production mechanisms. Document any non-orthogonal differences.

Where possible use the **same** general proof procedure and candidate matcher in their relevant routes, rather than comparing unrelated implementations. Use existing analyses/type inference if available. Let the automatic route access the identical explicit source properties, module contracts and cached facts underlying N/P; do not artificially deprive it of useful information to favour the explicit route. Conversely, when an interface fact must be newly established or a caller modified, charge that cost. If automatic discovery cannot infer a fact but can ask for it, retain this as a separately measured hybrid, including the escalation cost.

Implement the automatic mechanism over the declared common language/IR subset. It need not search arbitrary Rust or all LLVM IR. Compare a simple narrow matcher plus sufficient condition with a more flexible matcher/analysis if there is a demonstrated need. Record time spent building and reviewing the matcher, rule domain, extraction, cross-boundary analysis and proof-producing/discharging machinery. Do not claim that a pass must support all possible programs to be useful. A compiler-style mechanism can be opportunistic, conservative and cached; permit cheap prefilters and early rejection. Explicit invocation can itself be implemented by a simple transformation API, macro or named source directive with mandatory success or a reported unmet obligation. Do not add a hidden matcher to the explicit route without charging it.

For each candidate record: recognised region, eligibility condition, source of each fact, conditions unknown/false, certificate status, actual generated worker, and whether the condition is tested, proved or trusted. Validate supplied evidence precisely. A lying caller declaration must not be accepted as a proof. If an unknown requires a runtime guard, include its failure path, semantic validity and performance. A runtime condition that is false sometimes can still be a *legal conditional optimisation* with a correct fallback; classify it independently of unconditional applicability.

### Correctness and negative controls

Include changed buffers/alias/lifetimes, wrong or stale supplied proof, a correct full-width store for one contract but not another, wrong prefix or tail, misleading reservation, omitted calls/incorrect bindings, and independently constructed valid unfamiliar shapes. Test the actual artefact, not only the checker's return. Use guarded native tests, independent functional oracle and external Lean rechecking; measure review effort where the correspondence remains manually trusted. A semantic proof about a model does not establish actual resource compliance unless the resource semantics and correspondence hold. Unknown is not a proof of applicability. Keep false accepts, correctly rejected invalid cases, missed valid regions and unknowns separate. A false accept invalidates that version's relevant claim; perform any repair outside the frozen evaluation and report it.

## 34.5 — Generalisation has an up-front cost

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

Include a realistic incremental build/evolution sequence:
1. unchanged rebuild (cold and with warmed caches);
2. unrelated edit;
3. semantically equivalent change of syntax or helper organisation;
4. changed caller fact (e.g. writable extent withdrawn or ownership/capacity changed);
5. changed workload only (profitability changes, legality may survive);
6. one new implementation family or target property.

Check whether old evidence is still valid and whether the transformed code can be regenerated or simply retained. Test stale receipts. For the explicit route, charge maintenance of the named application and certificate; for the automatic route, charge rediscovery/rule repair only when necessary. Record whether a new proof, locator, analysis, transformation or mere measurement is needed after each change.

## 34.7 — Legality is not profitability

At least one primary case should have a legal transformation that is often not beneficial. After legality is established, compare:
- apply every verified legal opportunity;
- apply named opportunities selected by an agent using public cost/measurement evidence;
- a simple predeclared cost heuristic or profile-guided rule;
- optional adaptive measurement or cheap automated probe of uncertain cases.

Use an independently measured legal portfolio on development workloads as calibration; hold out input shapes, caller regimes and targets as practical. Freeze selection policy before reserve. Score resulting whole-program/whole-call performance, size and memory, missed worthwhile opportunities, legal-but-unprofitable applications and selection overhead. Separate cost of legality checking from cost of profiling/benchmarking and decision. Compare equal feasibility and correctness assurance; do not let a faster but illegal candidate win. Include optional no transformation and compile-time or boundary selection. Runtime guard and dispatch are optimisations with their own costs (as previously observed), not free ways to make applicability universal.

Where useful, compute **opportunity regret** of the available eligible portfolio against the best observed valid variant for the reserve regime. Report this as a bounded observed comparison, not true global optimum. Use paired/shuffled native timing, warm and fresh-process separation, independent seeds and placement/sibling controls. Keep unresolved rankings and class-level regressions. A correctness failure cannot be exchanged for a small time saving.

## 34.8 — Economics and interpretation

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

We particularly want to know the **incremental** economics of:
- E over D: when a checked reusable transformation is worth constructing instead of writing an implementation;
- P over N: when automating the discharge of applicability conditions is worth it;
- G over P: when automatically finding matching regions is worth it rather than naming the desired transformation;
- applying all legal transformations versus selective, workload-driven choices.

Possible results are that narrow explicit transforms work well, that automatic discovery is almost free and effective for common patterns, that generalisation is too costly at the observed reuse horizon, or that manual evidence production dominates all approaches. It may be best to keep a direct implementation, a domain-specific rule, or a general pass depending on the frequency, shape variation and cost of applicability. Evidence for one domain does not establish a universal optimum. Retain useful mechanisms without mandating their architecture in ordinary development.

## 34.9 — Deliverables

Under `experiments/34-applicability/` retain the pilot and frozen protocol, common specifications and exact claims, transformation and proof libraries, explicit API, automatic discovery/discharge tools, source/binary identities and candidate corpus with independent legality ground truth and reserve split, negative controls, agent/review logs, per-stage costs, raw performance results, maintenance and cache records, and reproduction instructions.

Report a matrix by phase, evidence route, site type and observed benefit. Include cumulative cost versus eligible deliveries, cost versus opportunity density/number of sites (cold and incremental), recognition/legality/unknown rates and profitability regret. Identify concrete examples where a named region, explicit caller fact or verified property saved work, and where automatic discovery found a useful opportunity an agent missed. Explain whether the dominant difficulty was recognising the pattern, establishing the property, constructing the reusable abstraction, validating the lowered executable or predicting profitability.

The result should tell us whether Darlington needs a library of *explicitly invocable checked transformations*, mechanisms for discovering their applicability automatically, both, or neither for the tested use cases. Do not build a general-purpose optimisation language to answer this question. Start with existing language, proof and compiler tooling and use a small explicit transformation interface if required.
