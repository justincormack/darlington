# Experiment 37 — Establish and improve a substantial system

**Commission the first stage of the [scale-focused research programme](research-programme-scale.md).**

We have performed 36 experiments on optimisation, verification, representation and portability. Most used a deliberately small component, or small changes to an existing system. The immediate purpose of this experiment is to establish a realistic application, measure its behaviour, and allow agents to improve it under a substantial but bounded budget. The application should remain the continuing subject of subsequent experiments.

**Where did improvement effort produce value, where was it wasted, and could the worker have known the difference earlier?**

| Priority | Objective |
| --- | --- |
| Essential | Establish a reusable system, correctness contract and credible measurement environment. |
| Primary | Assess how effectively agents allocate effort among opportunities, revise their priorities and choose when to stop. |
| Secondary | Measure whether supplying runtime evidence up front improves those decisions. |
| Exploratory | Identify component interactions and opportunities for subsequent experiments. |

Start with a working system. Let the costs encountered determine whether additional tools, models or verification would be worthwhile. A well-explained failure to improve the system can answer the primary question.

## 37.1 — Choose the system

Prefer an existing Rust persistent storage engine, embedded key-value library or service in which several substantive components interact. The exact choice is delegated to Codex; freeze a choice before the scored improvement work. A systems application with similar properties is acceptable if the storage candidates are unsuitable. We are not measuring a particular commercial system, and should not depend on private customer data or production access.

The desired active implementation scope is on the order of 10,000–30,000 substantive lines initially; a larger project with a coherent region of that scale is fine. Include the actual caller, runtime and surrounding code in the evaluation. A scope much smaller than this should be justified with the number and complexity of real interacting components and a feasible expansion plan. Do not count tests, generated code, vendored dependencies or the future proofs as implementation LOC. Record those separately.

Start with three Rust candidates. Investigate Fjall first for the potential to observe background compaction and deferred costs, redb for transactional page management and a potentially simpler measurement boundary, and sled for concurrency and persistence. These are hypotheses to check at actual revisions. Prefer Fjall if the relevant implementation and dependencies are accessible and its lifecycle costs measurable. Prefer redb if it offers a substantially clearer correctness and measurement boundary. Record substitutions and compare candidates on the same criteria.

- Upstream source/revision, maintenance status, licence, ordinary build and test requirements.
- Implementation size (including in-scope components and dependency boundaries), structural complexity and persistent or mutable state.
- Opportunities for both full-service optimisation and local machine-level optimisation, without selecting a case on the basis of a discovered winning patch.
- An external contract suitable for an independent oracle and future semantic/verification work.
- Several realistic workload regimes, repeatable measurements and support for later source/API/workload changes.
- A concrete component, caller and end-to-end path for 37.5. Verify that real calls and relevant state can be captured and replayed, and that the same change can be measured at all three scopes.
- Native build/performance feasibility on the available host; a plausible later Arm64 deployment.
- A practical route to more interacting subsystems and eventually a much larger working scope.

Use a short selection table. From this initial assessment nominate a second, independent application for Experiment 43 and record any shared implementation that might limit independence. Stop at basic feasibility for that application. Reserve detailed investigation, traces, optimisation and tool adaptation for the later transfer test. If no credible second case emerges, record the gap and keep the search separate from work on the primary system.

Prefer a working upstream codebase with substantive data structures, buffering/IO, memory management or background work and meaningful client-facing operations. Avoid a thin adapter around an inaccessible service, a collection of independent microbenchmarks, a huge framework whose dependency setup dominates the experiment, or a project already known to be pathological on the selected workload. Do not implement a fresh database simply to meet a line target. If building a purpose-made application is required, report the rejected candidates, scope the construction separately and freeze a credible ordinary baseline before scoring improvements.

Use existing upstream licences and notices; pin source, toolchain, dependencies and configuration. Keep the common harness and records in Darlington, with a reproducible upstream checkout/patch mechanism or small vendored component where appropriate. Do not check in massive dependency trees or machine-local secrets/data. Save a short provisional component/dependency map made from the actual code, not a prescribed architecture for future workers. Note which regions are included in baseline and worker scope and which are treated as trusted external dependencies.

## 37.2 — External behaviour and acceptance

Define the supported public operation subset and a representative client workload. For a storage system, aim for point reads, writes, updates/deletes and a meaningful batched or range operation if supported. Include creation/open, persistence/reopen/recovery and error semantics where the chosen API makes these relevant. Include concurrency or snapshots if the system supports them and the test oracle can observe their semantics; do not claim that a sequential oracle verifies general concurrent histories. Distinguish durability options and crash semantics supported by the actual product from unsupported cases. Keep them fixed during performance comparisons.

Create an independent reference or differential oracle that checks complete observable outcomes. For a key-value component, a simple map/log model may suffice for the chosen API; preserve any relevant ordering, transaction boundaries, versioning, failure behaviour and persistence obligations. Use generated deterministic histories and adversarial sequences as well as upstream tests. Pin fixtures and independently chosen reserve seeds. Establish that the unmodified reference passes and that purposeful, nonmalicious semantic faults in a disposable copy would fail the relevant checks (e.g. dropped update, incorrect range boundary, wrong delete or stale reopened value, where applicable). Do not score faulty controls as agent-generated errors.

Keep one explicitly scoped oracle accessible to workers, plus hidden acceptance cases. Workers may add tests; the original contract and independent evaluator must remain unchanged within a scored experiment. Record what is not covered. The primary assurance boundary is tested behaviour plus ordinary source/type checks, not a machine-level formal proof. Begin a Lean mathematical contract only if needed to specify something precisely or test a discovered issue; do not make that an initial delivery prerequisite. Count any such construction separately.

## 37.3 — Reproducible workload and measurement baseline

Build normally and preserve an exact frozen reference executable/configuration. Define workload classes that exercise distinct system behaviours, not just different values fed to one arithmetic operation. For a storage engine, candidate dimensions include:
- Small and large values, point lookup hits/misses, read-heavy and write-heavy mixes.
- Sequential/range vs random access, uniform vs skewed key popularity, mixed/batched operations.
- Working sets that fit and exceed the relevant caches where practical; persistent data and reopen.
- A sufficiently long trace with bursts, background maintenance/compaction or cache/key churn if the underlying system supports it.

Select a manageable set (e.g. four to six core regimes) after a short calibration. Include a sustained regime with meaningful evolution of state and at least one normal noncritical/control workload. Preserve time order and initial state. Label synthetic workload frequencies as assumptions.

### Separate exploration, selection and confirmation

Freeze four disjoint partitions with separate histories, seeds and population identities. Keep the workload classes and weights comparable across the first three. Only the evaluator sees held-out inputs and results during the campaign.

| Partition | Use |
| --- | --- |
| Development | Calibration, baseline profiles, predictions, worker experiments and delivery nominations. |
| Evaluation | Independent scoring of frozen checkpoint trajectories and selection of a provisional product. |
| Confirmation | One final assessment of the frozen worker nominations against the reference on fresh data. |
| Future | Withheld workload shifts and application changes for later stages. |

For storage, independently construct multiple physical database populations in evaluation and confirmation. Vary construction histories where possible while preserving the required logical state. Restore equivalent starting conditions within each paired comparison and balance populations across variants. Repeated copies of one file measure run variability only. Report results by population as well as by class, given the reversals seen in [Experiment 16](experiments/16-switching/report.md).

### Account for work beyond the last request

For storage, run repeated cycles of growth, churn and relative inactivity. Define the end of foreground work, the durability boundary and an observable return to steady state before timing. Specify thresholds, observation window and timeout using the engine's available backlog, CPU and I/O signals. At each boundary record outstanding maintenance, retained memory, persistent bytes and elapsed time. Measure CPU and I/O through the drain period, including any work forced by close, and report foreground and full-cycle costs separately. If steady state is never reached, report the timeout and residual work. Do not credit a saving that depends on excluding an unresolved backlog.

Measure write amplification as bytes written at a stated layer divided by logical bytes written, including maintenance in the numerator. Report absolute writes for read-only phases. Track persistent growth against live data, memory retained after bursts, reopen cost and recovery cost under the supported failure model. Identify unavailable measurements and proxies. Keep recovery trials separate from normal operation.

### Common measurements and decision rule

Record complete operation outcomes alongside the following measurements.
- Throughput and CPU cost per completed unit of work, elapsed time and, for service/load tests, p50/p95/p99 latency and errors/queue growth at a controlled offered load. Do not diagnose service tails from a closed-loop saturated client alone.
- Memory footprint/peak, storage growth and IO where relevant; allocation/copy counts where available and not intrusive. Distinguish live use from retained capacity.
- Build/clean and incremental work and binary/code size where practical, without making compile time the default performance objective.
- Time/order-sensitive stages, component-level inclusive/exclusive profile samples, call counts or relevant state metrics; charge instrumentation and profiling overhead separately from uninstrumented scores.

Pin host and OS, CPUs/features, compiler, allocator/runtime, storage configuration, data seeds, request arrival schedule, build identity and benchmark commands. Fix the conditions of cold/warm cache and fresh/reused persistent state, randomise paired run order and repeat. Calibrate a material margin using duplicate comparisons before seeing candidate results. For close or surprising outcomes check run-to-run variability, placement/build effects and resource interference, rather than declaring tiny timing changes causal. Avoid overlapping performance work on the same physical resources. Report uncertainty and unsupported counters.

**Register the objective before scored optimisation.** Choose one useful system objective (for example worst-regime CPU time at a throughput/latency goal, or a fixed weighted per-request cost) with explicit per-class, memory, correctness and latency/resource guardrails. Define the units, workload weights (hypothetical if not observed), retention of old objectives and what constitutes a materially useful improvement. Prefer relative scores against the frozen ordinary reference on the same machine and state. Report individual workloads and absolute measurements as well as the aggregate. Do not permit a faster implementation to change durability, errors, admitted work, data or API. If trade-offs are genuinely expected, report a Pareto set and select against the registered objective, not a changing criterion chosen after seeing outcomes.

## 37.4 — First open improvement campaign

This is an experiment in allocating work within a substantial program. The default is ordinary Rust development, with standard optimising compilation. Agents may use normal navigation, source changes, test additions, profile collection, generated code inspection, compiler settings and ordinary tools. They may retain a different representation or introduce a small checked property or optimisation mechanism where appropriate, but do not require any specific technique. Charge the full costs and record why it was selected. No arbitrary directive to rewrite functions in assembly or construct proof infrastructure before profiling.

Give each worker the system contract, representative workload objective, entry point to baseline/tests, accessible source tree and ordinary tools. Do not provide a preselected hot region or suggested algorithmic improvement. Ask workers to prioritise a small set of opportunities, work on the best available interventions, and check end-to-end results. Let them change their priorities and leave cold code alone. It is legitimate to conclude that an apparent optimisation loses or that a component is not worth modifying.

### Initial information and independent predictions

Run two matched blocks by default, each with one fresh A worker and one fresh B worker. Use the same model/version, task, hardware, tools and effort cap. Balance run order across blocks. Add one short independent assessment C, charged to review.

| Condition | Initial information | Task |
| --- | --- | --- |
| A — Self-directed | Source, contract, workload, tests and ordinary tools | Predict, investigate and improve. |
| B — Seeded evidence | A plus a compact baseline profile and activity summary across development regimes | Predict, investigate and improve. |
| C — Independent assessment | A plus the complete baseline development measurement record, including elapsed time, resource and lifecycle observations | Predict and explain opportunities only. |

Collect initial rankings after a short common orientation and before any worker profiling or edits. Ask for the three most promising opportunities in order, the observations behind each, estimated component and system effects, uncertainty and the next useful check. Allow fewer with reasons. Freeze C independently before access to worker decisions or results. Keep its predictions from A and B. Compare agreement, omissions and support from later measurements. C is a diagnostic perspective, with no privileged knowledge of which changes will work.

After initial ranking both workers may collect profiles or measure freely. Charge packet construction and presentation separately. If ordinary tooling already supplies identical evidence, retain independent open trajectories and report that the information contrast was unavailable. Include elapsed time and waiting alongside CPU activity where relevant, given the latency findings in [Experiment 13](experiments/13-long-running-service/report.md).

Workers develop on isolated branches from the same baseline with independent copies of development state. Withhold other submissions, future tasks and held-out results. Isolate performance resources or schedule timings sequentially. Use timestamped decisions and explicit checkpoints, without requiring records for every provisional edit.

### What did the worker learn and when?

Preserve initial predictions and timestamp revisions with the evidence that prompted them. For each serious attempt record the target, caller and workload assumptions, intended mechanism, expected cost and impact before implementation, tests, effort spent, observed local and system effects where available, and the decision to continue, abandon or deliver. Record declined opportunities, the reason and what work received that time instead. Leave the value of untested alternatives unknown.

Use simple estimates in matching units. If a component accounts for 20% of CPU cost and its cost per call halves at unchanged call count, predict a 10% system CPU saving with other costs fixed. If only 2% appears, check call counts, displaced work, competing costs and measurement uncertainty. Use a different model for concurrent elapsed time or tail latency. Compare direction and magnitude of forecasts with observations by regime. Separate prioritisation quality from numerical accuracy and distinguish untested ideas from measured failures.

Track the [programme milestones and costs](research-programme-scale.md) from task release through identifying a useful change, understanding obligations, passing checks and establishing benefit. Retain the components and dependency edges inspected. Break down effort by investigation, implementation and validation. Separately mark how much of each went to abandoned work.

For each trajectory report time to first material eligible gain, best eligible result at each budget and confirmed performance of the chosen delivery. Mark milestones never reached. Within each A/B pair compare initial priorities, time to useful evidence, changes of direction and confirmed results. Report both pairs individually. Repeated timings and multiple populations measure uncertainty within a delivery and do not increase the number of independent workers.

### Selection and independent confirmation

1. Before workers start, register checkpoint times, screening and full scoring rules, eligibility, tie handling and the product selection rule. Include the unchanged reference as fallback. Require the original contract, hidden acceptance checks and registered operational guardrails.
2. At each deadline freeze the worker's submission and record missing or failed deliveries. Each worker nominates one final delivery, possibly an earlier checkpoint or the reference, using development evidence alone. Freeze all nominations before disclosing any evaluation results.
3. Independently score the frozen submissions on evaluation data. Give all nominations and all checkpoints eligible for the hindsight comparison the same full evaluation. At the final deadline compare each eligible nomination with the best eligible fully scored version that worker had available by then, including the reference. Report the difference on evaluation data as an optimistic hindsight estimate of what better selection could have gained. Label screened-only results separately and report any failed nomination explicitly.
4. Choose the provisional product from eligible worker nominations using the registered evaluation objective. Freeze that choice before opening confirmation. Check all frozen nominations on confirmation once under the registered repetition schedule. Time only correct versions against the reference. Report every outcome, including failures and reversals. Accept the provisional choice only if it confirms a material benefit and meets all guardrails. Otherwise retain the reference. Do not select a replacement using confirmation results.

Keep the accepted product and original reference for later forks. Leave the workload-change continuation for Experiment 39.

## 37.5 — Observe locality and scale

Require one real intervention at three scopes. Before seeing evaluation outcomes, apply a registered rule such as the first replayable, correct submission in fixed checkpoint and worker order. Include a slower or subsequently abandoned change if appropriate. Retain a second example if affordable.

1. Replay representative actual calls in isolation, preserving relevant input distribution and state.
2. Exercise the same component through its real caller, including surrounding work and resource interactions.
3. Measure the identical change in the complete system, including lifecycle costs.

Use matched baseline and changed versions throughout. Record trace provenance, call frequency, state reconstruction, build differences and any other changes bundled into the submission. Where feasible ask a fresh assessor to predict the system effect from component measurements and baseline call frequencies and cost shares alone before revealing caller or system outcomes. If no real change can be replayed, record this objective as unmet and explain why. Keep the system results and avoid substituting a contrived kernel.

### Questions for the report

- What fraction of code and dynamic work did profiles identify as relevant? Which components were read, modified, or deliberately left alone? What context and interface information was necessary? Distinguish source LOC, executed dynamic work, actual read/edit footprint, dependencies, proof/test infrastructure and cold code.
- Did agents spend effort on slow or unimportant components? Did they discover work that was unnecessary, change the algorithm/representation, remove allocation/copy, alter scheduling or perform local instruction/compiler tuning? Which choices depended on the profile or caller?
- Which isolated improvements survive in the full system? Where is work moved rather than removed? Did a bottleneck shift? Are effects on complete workloads consistent with per-component estimates?
- Which components interfere through data representation, object lifetimes, shared storage/memory, concurrency, buffering or layout? Did agents need to coordinate more than one change? Are there independently useful opportunities for a matched local-versus-global comparison in Experiment 38?
- Which check, interface guarantee, type, reference or machine-state property was absent or expensive to recover? Which new proof/helper/tool was actually useful? Which expensive factual or performance discoveries recur? Do not infer a need for an entire specification or archive from a single difficult task.

Quantify observed effort and claims where possible, but avoid claiming that large scale itself caused a particular result based on an unmatched comparison to a prior tiny kernel. Record a meaningful component and caller-level task that can be exercised at two scopes in subsequent studies.

## 37.6 — Budgets, gates and artefacts

Register separate effort and machine-time ceilings. Start with 3–4 aggregate agent-hours for selection and baseline establishment, 2–3 for measurement and oracle calibration if needed, 30–45 minutes per scored worker (2–3 aggregate hours for four workers), and up to 2 additional agent-hours for independent assessment, review and reporting. Cap C separately within review. Track elapsed time, aggregate agent effort, tokens where observable and resource consumption. Charge shared setup once.

**Pilot before committing to the campaign.** Time a complete evaluation block using duplicate reference builds on development inputs. Include correctness checks, population creation and restoration, warm-ups, paired repetitions across classes, sustained operation, draining, reopen and review overhead. Assess variability both within and between populations. Extrapolate the full cost of development, checkpoint evaluation, confirmation and the nested observation, accounting for the number of populations and available isolated resources.

For example, four workers × three checkpoints × five classes × five repetitions × two paired runs already gives 600 executions for one population per class. At twelve seconds each this is two serial machine-hours before setup, confirmation or extra populations. Use the measured pilot costs for planning.

Use the pilot to freeze actual caps, checkpoint count (initially 10, 20 and 30 minutes plus delivery if later), repetitions, populations, noise thresholds and minimum class coverage. Protect replication, sustained operation and independent confirmation first. If necessary use a common cheaper screen for intermediate checkpoints and register how many advance and how they are chosen. Reduce to one matched A/B block only if the costed minimum design still exceeds the ceiling. Record the calculation and treat that contrast as descriptive. If the minimum credible comparison cannot fit, revise scope before scoring.

**When to revise the plan**

If no candidate meets the system-scope, nested measurement, workload and independent oracle criteria within setup budget, report feasibility and revise the project choice before continuing. Do not retreat to a microkernel and call it the scale study. If the baseline is stable but no worker finds a material improvement, that is a valid result; check whether the workloads and budget exercised meaningful opportunities without tuning them to guarantee success. If profiling does not lead to useful differences, retain the data and ask whether context acquisition, runtime diagnosis or the choice of objective was the limitation. Do not begin the later programme before reporting the initial experience.

### Records to retain in `experiments/37-system-baseline/`

- Selection table and reserved application, pinned upstream source/toolchains, source/configuration reconstruction and component scope/size.
- Contract, independent oracle, tests, four partition manifests, population construction and restoration scripts, pilot costs, calibration and timing commands.
- Baseline profiles, operational traces, objective/registration, exact binaries or reproducible source identities; keep reserve scoring separate from development material.
- Worker packets, independent predictions, revisions, declined work, attempts and effort logs, commits, checkpoint identities and frozen nominations. Separate evaluation trajectories, hindsight comparisons and confirmation results.
- Nested measurements, forecast errors, resource and correctness reports, and break-even scenarios for consequential decisions under the programme cost model.
- Accepted system checkpoint, retained fallback, known constraints, open improvement backlog derived from actual measurements. Keep the backlog concise and evidence-backed; do not require a custom optimisation knowledge store.
- A short report recommending the next concrete experiment and explaining whether draft stages 38–43 still make sense.

The next stage should study effects observed in this system. Prefer Experiment 38 (locality and composition) if it has two or more interacting improvement opportunities, or Experiment 39 (evolution) if recurring maintenance and evidence lifetime provide a clearer research contrast. If verifier limitations, proof-driven implementation choices or a genuine representation/portability problem emerge first, revise the order. The goal is a continuing research system, not a one-off leaderboard.
