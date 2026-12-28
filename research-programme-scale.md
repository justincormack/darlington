# Darlington — Software improvement at scale

## Research direction after Experiment 36

Darlington studies how agent development changes the economics of software implementation, optimisation, verification and portability. The first 36 experiments moved from explicit source optimisations and property-driven selection to runtime-directed improvement, verification and exploration, compiler decomposition, machine-code correspondence, and separately maintained native implementations. See the [README](README.md) and [experimental record](experiments/) for their results.

The next phase is about **scale as an experimental variable**. We have learned a great deal from small, carefully controlled computations, but much less about which mechanisms remain useful when those computations are embedded in a substantial, evolving system.

We are not proposing to replace compilers, write a new language, formally verify an entire existing application, or require a global optimisation database. Nor are we proposing to optimise the entire codebase. We want to discover which forms of development and improvement work are worthwhile, where they should be applied, and which reusable capabilities make them more effective at realistic scale.

### Why scale might change the results

- Agents have often reconstructed optimisation history and local invariants cheaply. Reconstructing the relevant context across a large dependency graph or after months of changes may behave differently. The saturation of small maintenance tasks limits what our negative evidence establishes.
- Assembly has been competitive to develop and maintain in Experiments 27, 35 and 36. This does not imply that maintaining an entire large application in assembly is sensible. It may imply that maintaining a small number of explicit native implementations is economical even on several architectures.
- Intermediate verified models have not consistently paid for themselves in small proof tasks. At scale, stable contracts and proof boundaries might buy much more locality. Conversely, composing them may introduce substantial new costs.
- Dense search and reusable verification increased the number of feasible candidates, but often did not improve the final delivery. Larger systems may contain more interactions worth exploring, or make dense enumeration even less economical.
- Explicit source choices have often been effective, but eliminating compiler work was not generally beneficial. We need to determine which parts of a real program should be optimised manually, specialised, compiled conventionally, generated cheaply, or optimised for size.
- The strongest sharing results have concerned semantic properties and reusable verification/checking tools. Their amortisation across an actual system with repeated changes remains largely unmeasured.
- Runtime regime shifts, caller dependencies and link/data layout affected earlier results in ways local code inspection could not predict. At scale, changes to a component can also change the costs of other components and the location of the system bottleneck.

These are hypotheses rather than assumptions that all earlier results will reverse.

## Central research questions

1. **Allocation of improvement effort.** Can agents identify which small fraction of a substantial system is worth improving, allocate effort among alternative strategies, and decide when to stop? Does runtime information help them do this more effectively than source inspection or compiler output? How should speed, size, latency, resource and correctness priorities differ between components?
2. **Local versus system-wide improvement.** When can independently improved components be assembled into a better system? Which effects cross boundaries (layout, ownership, allocation, buffering, scheduling, cache behaviour, concurrency, call frequency, workload distribution)? When are joint rather than local interventions necessary?
3. **Abstraction and composition at scale.** What interfaces, types, semantic properties and executable reference models let agents work effectively on components without reconstructing the whole program? Can correctness arguments and performance evidence remain valid under composition and change? How does interference between models, assumptions and implementations affect locality?
4. **Economics of representation and portability.** Which representations are useful for the small number of hot or resource-sensitive components, relative to ordinary source for the rest? Can shared Lean specifications and independent native implementations coexist economically in a large ecosystem? Can explicit portable IR capture useful decisions rather than requiring architecture-specific rewrites? How much work is needed to select or regenerate such components?
5. **Cumulative improvement.** As behaviour, workloads, targets and code change, what should be retained? Are local source, tests and Git still sufficient, or is there a recurring cost that justifies an interface property, proof, model, transformation, measurement artifact or retrieval mechanism?
6. **Reusable tools versus individual solutions.** When is it worth investing in an improved verifier, generator, analysis or transformation library rather than solving an immediate application problem? Can the environment learn where its own tooling is the constraint?
7. **Cost of understanding the system.** How much of the budget goes into finding a useful intervention and understanding its correctness obligations? When does this exceed implementation or validation effort? Which interfaces, navigation aids or retained evidence would reduce repeated investigation?

A central idea is that optimisation is an optional continuing activity, applied selectively to economically important code. The ordinary development workflow must remain possible. Routine development builds should not repeat expensive reasoning just because it was useful once.

## Experimental setting

Use one shared system for a longitudinal research programme, rather than a new unrelated kernel for each question. Start at the scale of roughly 10,000–30,000 substantive implementation lines in the active application, or a larger existing system with a similarly sized coherent working region. Ultimately seek a system or relevant subsystem approaching 100,000 implementation lines if the questions and budget justify it. Record source size and dependency scope; do not manufacture lines to meet a quota. Number of components and their interactions, state, realistic workloads, operational duration and frequency of change matter more than LOC. Do not treat compiler dependencies, vendored code, generated files, proof or test LOC as interchangeable with implementation LOC.

A small storage engine or persistent key-value service is an attractive first choice: state, data structures, memory ownership, concurrency or background work, persistence, variable workloads, real resource trade-offs and an observable API. A query engine or other systems application can qualify if it affords the same contrasts. Prefer an existing or established codebase with a usable baseline and independent oracle; building a brand-new system from scratch would otherwise conflate development, design and optimisation. Do not choose a case solely because a known optimisation makes it look good. We should not invent a need for a low-level kernel or introduce contrived work just so our prior tools can handle it.

Use ordinary Rust as the practical baseline where suitable, retaining standard ecosystem builds. Use Lean selectively for mathematical properties, interface contracts and checked refinement where justified. Other languages, C, LLVM IR, Cranelift or assembly can be used for experimentally important regions. Initially concentrate on a single native deployment, then reserve meaningful second-architecture tests (AMD64 and Arm64) rather than assume portability from cross-compilation. Include real multi-component requests, not just standalone microbenchmarks.

Before choosing the system, check that it supports:
- A meaningful stable external contract and an independent model/oracle or robust differential/reference checks. For a persistent system include reopen/recovery and error semantics within declared scope.
- Several workloads with different bottlenecks and meaningful throughput, latency, memory or storage costs.
- The ability to introduce new functionality and change caller/representation requirements while preserving or deliberately revising the public contract.
- At least three interacting components that the workers can understand and modify, including cold or non-critical code as well as hot paths.
- A real operation that can be measured in isolation, through its caller and in the complete system.
- Reproducible native builds and operational measurement with an affordable repeated-test budget.
- A route to larger scope without obscuring all results with integration overhead.
- Reproducible licensing and tool access; pin the upstream revision and record any modifications.

[Experiment 37](experiment-37-system-baseline.md) established the shared system and ran the first bounded improvement campaign. Later stages remain provisional.

During selection, identify a second, independent application for prospective validation in Experiment 43. Record the candidate revision, suitability and extent of initial inspection. After basic feasibility checks, leave it untouched until the policies and predictions to test have been frozen. Keep it out of workload design, tool development, profiling and optimisation for the shared system. If it becomes unusable, document the reason and choose a fresh case under the same criteria before testing transfer.

## Common longitudinal experiment structure

Maintain a known reference and a sequence of immutable delivered checkpoints. At each checkpoint:

1. Supply the current product contract, required change, workload information and permitted tooling.
2. Let an agent explore the system, select valuable work, improve implementations and establish appropriate evidence.
3. Evaluate correctness, per-class resource and operational performance, and total effort; retain the last accepted version and record failed or unresolved alternatives.
4. Introduce an independently chosen workload, functional requirement, deployment or source change. Some prior choices should remain valid; some should stop paying; some assumptions should change. Recheck earlier correctness and operational outcomes in addition to the current task.

The product trajectory continues from accepted changes. Controlled comparisons fork from the same immutable checkpoint and receive matched task packets, budgets and evidence. Use independent or replicated sessions for important contrasts, withholding subsequent tasks, held-out workload data and competing submissions from workers. Study one or more evolving histories, but do not mistake successive checkpoints on one history for independent replications. Where results from one round motivate a later round, register the intervention before evaluating it on held-out workloads or tasks. Keep an unmodified baseline and comparison checkpoint even if the winning implementation becomes the next reference.

Do not force workers to read all code or all available evidence. Allow normal navigation, tooling, profiling, conventional compilation, tests and local proof work. Where a restriction is itself the experiment, state it explicitly. Worker choices about how much code and evidence to inspect are important observations. Do not tell them in advance which functions to optimise or that they must use assembly, a proof or any particular tool. For matched mechanism tests only, freeze the relevant decision or target region in order to isolate the intervention.

### Measuring scale, rather than simply making tasks harder

Use nested, meaningful working scopes where possible:
- A component in isolation with its operation contract and representative calls.
- The same component behind its actual callers and interacting resources.
- The whole application including competing bottlenecks, concurrent or background work, and lifecycle effects.
- Later a larger working scope, dataset, number of interacting subsystems, or evolution history.

For selected tasks compare the same requested change at two scopes (with identical component implementation and equivalent observable contract wherever possible). Measure context acquisition, dependency discovery, agreement with local predictions, global effects and work required to revalidate. Avoid adding irrelevant files or hiding economically relevant effects solely to make a context-window benchmark. A larger dataset stresses runtime scale but does not by itself establish a software-development scale effect. Long histories, dependency depth, number of components and actual code scope are separate factors. Record them.

Record elapsed time from task release to the first promising intervention, identification of its correctness obligations, the first version that passes the relevant checks and the first credible evidence of system benefit. Record the components and dependency edges inspected along the way and what information resolved uncertainties. Use observable milestones in existing work logs, flag estimates and leave unreached milestones explicit. Distinguish time spent actively investigating from elapsed time to a milestone, which can include builds and other work.

### Economics of an intervention

For each consequential decision, choose a reference, a deployment horizon and a unit of completed work at the required service quality. Keep a small account in physical units.

| Quantity | What to retain |
| --- | --- |
| Initial cost | Discovery including failed attempts, implementation, verification and integration. Record shared preparation once. |
| Recurring cost | Incremental build, validation, deployment and maintenance costs against the reference, with event counts over the horizon. |
| Operational saving | Reference cost less delivered cost per completed unit, by workload class, including deferred work. Record performance and capacity constraints alongside it. |

For a resource such as CPU-seconds, let `s` be the workload-weighted saving per unit, `I` the initial cost and `R` the total additional recurring cost over that horizon. At volume `N`, the net saving is `N × s − I − R`. With positive savings and fixed non-negative overhead, break-even volume is `(I + R) / s`. If savings are non-positive, extra volume cannot repay positive overhead. If maintenance or workload mix varies with volume, evaluate the corresponding scenarios directly.

Keep agent-seconds, CPU-seconds, storage consumption over time and peak capacity separate. A CPU break-even point alone says nothing about repayment of agent effort. Combine resources only under explicit conversion or price assumptions. Show sensitivity to deployment size, workload mix and change frequency, marking which inputs were measured and which were assumed. Update cumulative estimates on the accepted trajectory as later stages supply actual costs and savings. Measure combined changes against the retained reference to avoid adding overlapping benefits.

### Outcome measures and comparability

- **Delivered behaviour:** exact task acceptance, independently checked errors and regressions; record proof scope and trusted boundaries separately from testing. Do not compare a partially verified client with a wholly verified client as if assurance were identical.
- **Operational outcome:** end-to-end throughput, latency percentiles and completion under offered load when appropriate, CPU, memory, storage/IO, allocation and executable size; full request and lifecycle costs. Per-class and tail-sensitive results, not just weighted averages. Record time order and memory/cache state where relevant. Calibrate and repeat to establish material margins. Compare native targets against their own frozen references, never use emulated timing for native performance conclusions.
- **Effort:** setup, understanding and profiling, discovery, implementation, proof construction, verification checking, independent review, build/compile/link, repair, cross-target adaptation and revalidation. Measure elapsed time and aggregate agent work/tokens where observable. Record infrastructure inherited from earlier experiments as well as newly constructed; no invented dollar prices. Avoid double-counting tool time already within session time.
- **Allocation:** components read/changed, worker nominations and abandonment decisions, observed hot/cold activity and time spent on improvement, including wasted effort, best eligible outcome versus cumulative budget. Report failed searches and displaced work. Raw LOC or number of candidates is not a measure of effectiveness.
- **Locality and interaction:** affected interfaces, dependency edges, proof repair/replay scope, invalidated assumptions, cross-component changes, local predicted vs system-observed performance, and effects of combinations. Record current binary/build identities, resource and semantic guarantees, and workload provenance. Do not attribute noise or changes in code placement to a specific source transformation without controls.
- **Amortisation:** initial preparation vs marginal cost on successive delivery and deployment. Estimate payback scenarios under stated workload volumes and prices if useful; do not imply a measured general crossover from one trajectory.

Give each experiment common acceptance tests, independent hidden fixtures and a material performance margin established on a calibration workload. Distinguish exploratory evidence from scored outcomes. Save enough commands and identities to reproduce. Repeated live experiments should avoid interference with each other and with scored runs. Prefer simple code, ordinary Git history and targeted decision/assumption records by default; additional persistent representations/tooling require a measured use or a specific prospective test.

## Draft research stages (subject to revision)

These form a research backlog on the shared system. They may merge, move, be dropped, or receive new numbers as evidence accumulates. Only 37 is a detailed execution specification at this point. Write a full task registration before each later study; do not preregister claims about mechanisms whose actual cost and applicability we do not yet understand.

| Stage | Main question | Draft intervention and result that would justify proceeding |
| --- | --- | --- |
| **37 — Establish and improve the system** | How effectively do agents allocate a bounded improvement budget? | Establish a reusable system and reserve an independent application. Compare forecasts, effort, abandoned work and confirmed deliveries. Test whether supplying profiles up front changes priorities. Follow one intervention from component to caller to system. |
| **38 — Locality and composition at scale** | Do individually good changes compose? | Use two or three real opportunities from 37 in interacting components. Compare isolated improvement, sequential local improvement and joint system-aware refinement at matched budget; use a small factorial control for valid independent combinations. Include deliberately cold regions or unchanged downstream costs as controls. Check context and boundary effects, and add a narrowly scoped interface property if it can resolve a specific interference. |
| **39 — Continuing improvement and change** | Does improvement survive meaningful system evolution? | Follow the accepted system through several withheld workload, feature, caller/representation or upstream changes. Track bottleneck migrations, implementation and evidence reuse, regressions and proof repair. Compare ordinary source/Git/tests with selective evidence or a small reusable capability only if 37–38 identify repeated reconstruction/repair costs. Include sustained operation, not only batches. |
| **40 — Composition of semantic and resource guarantees** | Can local correctness guarantees make substantial system edits safer or cheaper? | Select a real interface with meaningful memory/ownership, capacity, atomicity, ordering or persistence consequences. Establish an independent executable reference and a precise Lean contract; connect actual implementation to the model to a stated assurance boundary. Compare direct and compositional arguments on changes that cross that boundary and compare against ordinary testing. Assess proof locality, proof gaps, counterexamples, assumptions and costs. Do not require whole-system formal verification. |
| **41 — Portable and specialised hot regions** | Which representation makes important regions economical to improve and maintain in the full system? | Choose critical regions from measured end-to-end profiles (or a size-sensitive cold region if indicated), retain ordinary source as reference. Compare explicit source, portable machine-oriented IR, and selected independent AMD64/Arm64 assembly with shared semantic properties; use native complete-system workloads and subsequent interface/workload changes. Test proof-driven implementation choices and verification coverage explicitly. Add portable LLVM/CLIF only where relevant; don't replace the whole application. |
| **42 — Allocation of exploration effort and tool investment** | Is it better to search further, change strategy, improve a tool or stop? | Use multiple outstanding opportunities and a common budget. Compare an open agent allocation policy to a small, explicit strategy such as structural shortlist plus local automation, periodic full-system profiling, or prioritisation by expected remaining impact. If repeated verification/correspondence or applicability costs dominate, compare an application-specific fix with a reusable tool improvement across independent later tasks. Account for tool creation and maintenance, not only marginal calls. |
| **43 — Scale transition and fresh validation** | Do conclusions generalise beyond this system and working scope? | Freeze the policy, predictions and most consequential matched comparisons before returning to the independent application reserved in 37. Test transfer on fresh tasks. Separately increase interacting scope in the original system where warranted. Include multi-target maintenance or long-term state changes where relevant. |

### Important experimental contrasts

These should be selected when the longitudinal study exposes the relevant mechanism, not run as a combinatorial cross-product immediately:

- **Local vs global:** equal-budget component-level search versus complete-system-aware search on the same change.
- **Evidence vs rediscovery:** ordinary Git/tests versus a precise selectively accessible artifact, at meaningful dependency depth and with a genuine risk of an invalidated assumption.
- **Shared code vs shared semantics:** independent target-specific implementations versus a portable worker, keeping the common specification, surrounding system and acceptance criteria fixed.
- **Mechanism investment vs direct repair:** application-specific proof or change versus reusable verifier/analysis/transform, measured over independent subsequent uses.
- **Exploration budget:** more diverse approaches versus more refinement of an existing approach, conditioning on actual operational impact and integration costs.
- **Compiler role:** normal release vs explicit semantic operation and thin lowering, holding the major strategy fixed; measure both development overhead and end-to-end benefits for important regions only.

The point of these contrasts is to learn mechanisms, not to rank representation choices across incomparable tasks.

## Programme status after Experiment 37

[The first campaign](experiments/37-system-baseline/report.md) established redb 5.0.1 and [accepted B1 CP3](experiments/37-system-baseline/workers/B1cp3.patch) with 19.0% lower weighted CPU cost on two fresh database populations. The first change in every trajectory targeted fixed-width search. All four made scans more expensive initially. Their later choices recovered that cost to different degrees. Neither initial profile access nor isolated search speed predicted delivery quality reliably in two pairs. Keep the original release, the accepted system and the independent application reserve.

Prioritise **38, locality and composition**. Test whether lookup and range improvements compose when page guards and generic accessors are shared. Start with separate and joint patches and matched client measurements. Include a comparator or workload for which an early equality exit is valuable. Use a reserved measurement window if possible. Shared-host interference made the elapsed cost of the first campaign much larger than the duration of the scored work. Leave the workload-change reserve for 39 and the independent application for 43.

## Decisions and intended outcome

At the end of each stage, update a short programme status entry: observations, uncertainty, which capability or abstraction would be worth investigating next, and how the next task selection depends on results. Keep the draft programme available; annotate revisions rather than silently replacing failed hypotheses. No commitment to run all proposed stages in order.

The intended outcome is an empirically grounded software development and improvement environment that lets agents allocate substantial effort to a small subset of the codebase, work compositionally where beneficial, and retain the implementations and correctness/measurement capabilities that pay for themselves. The environment should work with existing languages and compilers by default and allow selected low-level or verified alternatives. We want to determine whether such an approach remains effective at application scale, not to demonstrate that one representation can replace all others.
