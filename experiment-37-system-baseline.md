# Experiment 37 — Establish and improve a substantial system

**Commission the first stage of the [scale-focused research programme](research-programme-scale.md).**

We have performed 36 experiments on optimisation, verification, representation and portability. Most used a deliberately small component, or small changes to an existing system. The immediate purpose of this experiment is to establish a realistic application, measure its behaviour, and allow agents to improve it under a substantial but bounded budget. The application should remain the continuing subject of subsequent experiments.

This is not a competition to write the largest codebase, nor a mandate to optimise or verify every component. Do not start by constructing an optimisation environment, a new language, a machine verifier or a formal model of the entire system. Start with a working system and measure where such infrastructure might be worthwhile.

## 37.1 — Choose the system

Prefer an existing Rust persistent storage engine, embedded key-value library or service in which several substantive components interact. The exact choice is delegated to Codex; freeze a choice before the scored improvement work. A systems application with similar properties is acceptable if the storage candidates are unsuitable. We are not measuring a particular commercial system, and should not depend on private customer data or production access.

The desired active implementation scope is on the order of 10,000–30,000 substantive lines initially; a larger project with a coherent region of that scale is fine. Include the actual caller, runtime and surrounding code in the evaluation. A scope much smaller than this should be justified with the number and complexity of real interacting components and a feasible expansion plan. Do not count tests, generated code, vendored dependencies or the future proofs as implementation LOC. Record those separately.

Inspect two or three plausible candidates. Make a short selection table, describing:
- Upstream source/revision, licence, ordinary build and test requirements.
- Implementation size (including in-scope components and dependency boundaries), structural complexity and persistent or mutable state.
- Opportunities for both full-service optimisation and local machine-level optimisation, without selecting a case on the basis of a discovered winning patch.
- An external contract suitable for an independent oracle and future semantic/verification work.
- Several realistic workload regimes, repeatable measurements and support for later source/API/workload changes.
- Native build/performance feasibility on the available host; a plausible later Arm64 deployment.
- A practical route to more interacting subsystems and eventually a much larger working scope.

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

Select a manageable set (e.g. four to six core regimes) after a short calibration. Include a sustained regime with meaningful evolution of state and at least one normal noncritical/control workload. Use realistic request sequences and independently generated contents, not only repeatedly reading a fixed small batch. Preserve the time order and initial state. Distinguish training parameters and seeds from held-out scenarios; preserve both. Reserve at least one regime shift for subsequent stages and a separate reserve for current scoring. Do not claim synthetic workload frequencies are production traffic.

Record complete operation outcomes and:
- Throughput and CPU cost per completed unit of work, elapsed time and, for service/load tests, p50/p95/p99 latency and errors/queue growth at a controlled offered load. Do not diagnose service tails from a closed-loop saturated client alone.
- Memory footprint/peak, storage growth and IO where relevant; allocation/copy counts where available and not intrusive. Distinguish live use from retained capacity.
- Build/clean and incremental work and binary/code size where practical, without making compile time the default performance objective.
- Time/order-sensitive stages, component-level inclusive/exclusive profile samples, call counts or relevant state metrics; charge instrumentation and profiling overhead separately from uninstrumented scores.

Pin host and OS, CPUs/features, compiler, allocator/runtime, storage configuration, data seeds, request arrival schedule, build identity and benchmark commands. Fix the conditions of cold/warm cache and fresh/reused persistent state, randomise paired run order and repeat. Calibrate a material margin using duplicate comparisons before seeing candidate results. For close or surprising outcomes check run-to-run variability, placement/build effects and resource interference, rather than declaring tiny timing changes causal. Avoid overlapping performance work on the same physical resources. Report uncertainty and unsupported counters.

**Register the objective before scored optimisation.** Choose one useful system objective (for example worst-regime CPU time at a throughput/latency goal, or a fixed weighted per-request cost) with explicit per-class, memory, correctness and latency/resource guardrails. Define the units, workload weights (hypothetical if not observed), retention of old objectives and what constitutes a materially useful improvement. Prefer relative scores against the frozen ordinary reference on the same machine and state. Report individual workloads and absolute measurements as well as the aggregate. Do not permit a faster implementation to change durability, errors, admitted work, data or API. If trade-offs are genuinely expected, report a Pareto set and select against the registered objective, not a changing criterion chosen after seeing outcomes.

## 37.4 — First open improvement campaign

This is an experiment in allocating work within a substantial program. The default is ordinary Rust development, with standard optimising compilation. Agents may use normal navigation, source changes, test additions, profile collection, generated code inspection, compiler settings and ordinary tools. They may retain a different representation or introduce a small checked property or optimisation mechanism where appropriate, but do not require any specific technique. Charge the full costs and record why it was selected. No arbitrary directive to rewrite functions in assembly or construct proof infrastructure before profiling.

Give each worker the system contract, representative workload objective, entry point to baseline/tests, accessible source tree and ordinary tools. Do not provide a preselected hot region or suggested algorithmic improvement. Ask workers to prioritise a small set of opportunities, work on the best available interventions, and check end-to-end results. Let them change their priorities and leave cold code alone. It is legitimate to conclude that an apparent optimisation loses or that a component is not worth modifying.

Before the first implementation change, ask for a concise initial set of candidate interventions and the observations behind them (not a lengthy planning exercise). Log later decisions and what evidence changed them. For each attempt record target region, intended mechanism, time, tests, measured outcome where available, event of abandonment/acceptance and relevant caller/workload assumptions. Allow agents to investigate components using profiles or local measurement, then require complete-system reserve evaluation for delivered versions. Avoid forcing them to submit every provisional edit; only explicit attempts and checkpoints need records.

Suggested first-pass scored budget: 30–45 minutes per open worker trajectory, with checkpoints at approximately 10, 20 and 30 minutes (plus the final checkpoint if longer). Use the same model/version, tool access, task, hardware and effort caps for matched workers. Calibrate session size and system runtime before registering the actual budget. Prefer at least two independent trajectories; if feasible use two matched blocks of the following light-touch comparison:

- **Self-directed:** normal project, contract and workload harness; the worker may decide whether/when to collect profiles.
- **Seeded evidence:** identical starting state and tools, plus a compact baseline profile/activity packet collected in 37.3, covering diverse workload regimes but without suggested source changes.

Both may collect profiles thereafter. This tests whether providing system-level runtime signals up front improves allocation, not whether forbidding profiling makes agents worse. Record the cost of collecting and presenting the packet. If only a single paired run is feasible, treat the comparison as descriptive. If the contrast is already uninformative because baseline tooling exposes identical data automatically, report it and run independent open trajectories instead of manufacturing an information asymmetry.

Workers develop on isolated branches from the same baseline, with independent training state and no access to other branches, upcoming tasks or held-out results during the run. When they overlap, isolate performance resources or schedule timed runs sequentially. Keep an accepted, tested baseline as fallback (not a claim of formal verification). A failed attempt does not become a product checkpoint. An independent evaluator scores exact frozen submissions, including those delivered before earlier deadlines. Measure at equal budget, preserve unsuccessful attempts and report if preparation, benchmarking or integration consumed most of the effort. Do not promote a candidate solely because it had a faster microbenchmark or better profile.

Optional second brief continuation: after selecting an eligible deliverable, disclose a new profile or workload regime from a reserve separate from final scoring. Give a fresh maintainer the accepted checkpoint and normal artifacts, and a matched short budget to re-evaluate priorities. Record which changes are kept, reverted or extended. This is a pilot for the later evolution experiment, not a substitute for a multi-round history. Do not spend the full Experiment 39 budget here.

## 37.5 — Observe locality and scale

For at least two real nominated interventions, if feasible score the same version in a component-level test (operation API or actual caller), and complete-system test. Keep input/state conditions as comparable as possible. Do not construct contrived kernels only because they isolate earlier experimental techniques.

Report:
- What fraction of code and dynamic work did profiles identify as relevant? Which components were read, modified, or deliberately left alone? What context and interface information was necessary? Distinguish source LOC, executed dynamic work, actual read/edit footprint, dependencies, proof/test infrastructure and cold code.
- Did agents spend effort on slow or unimportant components? Did they discover work that was unnecessary, change the algorithm/representation, remove allocation/copy, alter scheduling or perform local instruction/compiler tuning? Which choices depended on the profile or caller?
- Which isolated improvements survive in the full system? Where is work moved rather than removed? Did a bottleneck shift? Are effects on complete workloads consistent with per-component estimates?
- Which components interfere through data representation, object lifetimes, shared storage/memory, concurrency, buffering or layout? Did agents need to coordinate more than one change? Are there independently useful opportunities for a matched local-versus-global comparison in Experiment 38?
- Which check, interface guarantee, type, reference or machine-state property was absent or expensive to recover? Which new proof/helper/tool was actually useful? Which expensive factual or performance discoveries recur? Do not infer a need for an entire specification or archive from a single difficult task.

Quantify observed effort and claims where possible, but avoid claiming that large scale itself caused a particular result based on an unmatched comparison to a prior tiny kernel. Record a meaningful component and caller-level task that can be exercised at two scopes in subsequent studies.

## 37.6 — Budgets, gates and artifacts

Register separate cost ceilings for system selection/setup, measurement and oracle construction, scored workers, evaluation/review and any experimental continuation. Suggested initial ceiling: 3–4 aggregate agent-hours for selection and baseline establishment, 2–3 for measurement/oracle calibration if needed, two matched blocks of 30–45 minutes per worker (2–3 aggregate hours), and up to 2 additional hours for independent evaluation/reporting and a small continuation. These are starting suggestions, not an authorisation to pursue unlimited setup; choose and record the actual bound based on available infrastructure before scored work. If native runtime is expensive, reduce repetitions or workload scope only according to a registered noise/coverage gate, not after seeing unfavourable outcomes. Track actual elapsed, aggregate agent effort/tokens and resource cost separately; shared setup is not free and should not be charged to each worker multiple times.

**Stop/revise gate:** if no candidate meets the system-scope, measurable workload and independent oracle criteria within setup budget, report feasibility and revise the project choice before continuing. Do not retreat to a microkernel and call it the scale study. If the baseline is stable but no worker finds a material improvement, that is a valid result; check whether the workloads and budget exercised meaningful opportunities without tuning them to guarantee success. If profiling does not lead to useful differences, retain the data and ask whether context acquisition, runtime diagnosis or the choice of objective was the limitation. Do not begin the later programme before reporting the initial experience.

Put experiment artifacts in `experiments/37-system-baseline/`:
- Selection report, pinned upstream source/toolchains, source/configuration reconstruction and component scope/size.
- Contract, independent oracle, tests and reserve manifests, data-generation scripts, calibration and timing commands.
- Baseline profiles, operational traces, objective/registration, exact binaries or reproducible source identities; keep reserve scoring separate from development material.
- Worker task packets, commits, checkpoint submissions, attempts and effort ledgers; independent evaluations, resource/performance and correctness reports.
- Accepted system checkpoint, retained fallback, known constraints, open improvement backlog derived from actual measurements. Keep the backlog concise and evidence-backed; do not require a custom optimisation knowledge store.
- A short report recommending the next concrete experiment and explaining whether draft stages 38–43 still make sense.

The next stage should study effects observed in this system. Prefer Experiment 38 (locality and composition) if it has two or more interacting improvement opportunities, or Experiment 39 (evolution) if recurring maintenance and evidence lifetime provide a clearer research contrast. If verifier limitations, proof-driven implementation choices or a genuine representation/portability problem emerge first, revise the order. The goal is a continuing research system, not a one-off leaderboard.
