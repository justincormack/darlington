# Darlington — Rust experiment series

## Brief for Codex

Extend Darlington from Lean to Rust. Read the [project README](README.md) and Experiments 01–05, especially the [activity-grid report](experiments/05-activity-grid/report.md) and its negative results. Treat optimisation as persistent development work alongside the standard compiler.

The main question is **which parts of the improvement workflow transfer between languages, and which depend on the semantics, representations and compilation mechanisms of a particular language?**

Start from the existing activity grid, whose behaviour, workload, source revisions and performance observations are already documented. Use ordinary Rust idioms and a competitive reference. Keep ordinary Cargo builds working without Darlington-specific tooling. Develop small reusable tools only when a recurring requirement becomes apparent.

Experiments 06–19 are complete, including the [OCaml comparison](experiments/11-ocaml-oxcaml/report.md), [profile-guided Rust study](experiments/12-profile-guided-improvement/application-report.md), [long-running cache service](experiments/13-long-running-service/report.md) and three ripgrep studies covering [ordinary maintenance](experiments/14-software-evolution/report.md), [a broken precondition](experiments/15-conditional-evolution/report.md) and [repeated switches](experiments/16-switching/report.md). The [compiler effort study](experiments/17-compiler-effort/report.md) compares the grid, ripgrep and Unicode table generation. The [retained evidence study](experiments/18-retained-evidence/report.md) tests maintenance with fresh agent sessions. The [caller guarantee study](experiments/19-silent-preconditions/report.md) separates summaries, proof source and on-demand access. Commit each standalone piece with its aim, evidence and conclusions. Keep significant intermediate findings and negative results in the record. Revisit later pieces as the evidence develops.

## Questions to carry forward

- How much value can Darlington add beyond a straightforward idiomatic Rust application?
- What improvements are already natural in Rust because it has unboxed representations, explicit ownership and native operations?
- Which opportunities from Lean disappear, and which remain or become more important?
- Can we use properties and proofs to justify source-level changes and cheap static selection in Rust?
- Can Lean remain a common semantic and verification environment without imposing a runtime dependency or special build system on Rust applications?
- Can we preserve source transformations, choices, evidence and negative findings across changes?
- How cheaply can a conventional compiler lower explicit source-level improvements?

## Experiment 06 — Matched Lean/Rust activity grid

[Results and reproduction](experiments/06-rust-grid/report.md) cover all five pieces. The [fresh evaluation](experiments/06-rust-grid/report.md#fresh-evaluation-065) identifies external report decoding and audit allocation as candidates for review. Experiment 07 followed up both. Experiment 08 checked the decoder and update models. Experiment 09 [tested the compiler and a changed receiver](experiments/09-rust-evolution/report.md).

Use three baselines to distinguish the effect of changing languages from the benefit of changing the implementation.

| Baseline | What to hold fixed or vary |
| --- | --- |
| Existing packed Lean service | Rebuild the final Experiment 05 service and rerun it alongside Rust. Keep historical timings and boxed Lean as context. |
| Algorithmically matched Rust | Match Lean's algorithms, logical and physical layouts, caller obligations and measurement boundaries. Document any unavoidable differences. |
| Idiomatic Rust | Preserve the observable contract. Use the simplest competitive safe Rust implementation, allowing the algorithm, layout and ownership strategy to change. |

From the first Rust build, pin stable Rust and record ordinary Cargo builds. Measure a clean build, a cached no-change build and a representative source edit with dependencies cached. Save the edit, profile, incremental settings, effective flags, wall time and CPU time where available. Repeat comparable edits for both Rust services. Keep the optimisation-level matrix for Experiment 09.

### 06.1 — Shared semantics, corpus and independent oracle

Make the first deliverable a small language-independent corpus of input bytes, workload parameters and expected outputs. Use the [Experiment 05 wire generator](experiments/05-activity-grid/Reports.lean) and [boxed reference](experiments/05-activity-grid/Main.lean.in) to pin the contract.

- Use eight rows, six intervals, odd and even widths and deterministic full-width initial values including saturation edges. A scheduled stride of zero gives an empty scan.
- Preserve the six scheduled packets or twelve tagged external fragments, the bounded reorder window and little-endian IDs. Keep the existing well-formed framing and tag assumptions explicit.
- Count a sensor once per interval, including retransmissions across fragments. Reject the whole interval on any out-of-bounds ID, including one following a duplicate. Still emit totals for the unchanged grid.
- Saturate cell increments and wrap row and rectangle sums. Preserve the previous-cell sample, query shapes, digest order and pre-update archives for intervals 0 and 2 when auditing.

Extend the [independent Python oracle](experiments/05-activity-grid/verify.py) to read the supplied wire inputs and emit per-interval acceptance, cells, old sample, row totals, rectangle sums and archived grids. Its current digest model reconstructs a fixed schedule and fails on stride zero. Keep the existing batch checksums as a regression check. Run the same cases through the Lean reference and each Rust implementation. Compare full outputs outside timing. For random external reports, supply the logical ID lists to the reference independently of the wire decoder under test.

Include edge cases and seeded random reports. Cover empty intervals, row boundaries, repeated IDs, invalid suffixes, wrapping sums, saturation and archive stability after later writes. Keep malformed framing tests separate from the matched workload and state the expected handling before testing them. Reserve fresh workloads before tuning. Reuse the corpus in Experiment 08.

### 06.2 — Matched reduction harness and placement controls

Start performance work at the [reduction boundary](experiments/04-efficient-primitives/reduce.c). Compare the existing general and aligned C reductions, a wrapping Rust reduction over valid `&[u64]` and a little-endian Rust byte-slice reduction. Define the handling of incomplete words. Never construct a typed Rust slice from a misaligned byte address.

Cross implementation, data alignment and code placement for the principal comparisons. Use **at least two controlled code placements** even when the first result looks unsurprising. At each placement start from the same 16-byte-aligned payload and test byte offsets 0, 8 and 1 at equal logical lengths. Keep the aligned C path to addresses satisfying its 16-byte requirement. At offset 1 use only byte-safe paths. Record actual payload and hot-loop addresses and check what changed in the linked instructions. If placement cannot be controlled, report that limit on attribution.

Where practical, put Rust and C kernels in the same executable with shared storage and fixed call boundaries. Include a negative control where both choices execute the same general loop. [Experiment 05](experiments/05-activity-grid/report.md#control-for-code-placement) found large differences after relinking even with identical loop instructions.

Vary row length, scalar tails, reuse and working-set size. Report parsing, conversion, call and dispatch costs. Inspect release assembly for vectorisation, bounds checks and code size. Only add explicit SIMD, target features or unrolling if the ordinary code leaves a meaningful opportunity.

Before porting the service, try one small Rust fragment, such as the wrapping reduction, with an existing verification tool. Record whether the tool accepts the pinned compiler and constructs used. If it cannot run, document the blocker and continue the baseline with ordinary Cargo. Use this check to inform candidate selection for Experiment 08.

### 06.3 — Algorithmically matched Rust service

Implement the grid as a small Cargo project. Match the final packed Lean policies first. Use disjoint range scans with current-value updates for scheduled input and bounds-checked snapshot updates for external input. Preserve the [service phase boundaries](experiments/05-activity-grid/Layout.lean.in), including decoding, output consumption and final release. Generate the wire outside the timed region and decode it inside.

Match early sampling, retaining the previous grid through the update, and keeping selected originals until the final audit. Where useful, try shared storage with explicit copy-on-write and verify actual copy counts in untimed probes. Record which differences in allocation, copying and representation remain.

Separate direct production from checkpoint ingestion. [Lean's conversion path](experiments/05-activity-grid/Main.lean.in) includes producing a boxed checkpoint and packing it. Define the starting format, ownership, required lifetime and timed work for each checkpoint case. For a matched conversion, give both ports the same source representation and charge both for the same stages. If that is impractical, label the native checkpoint paths separately and limit direct cross-language claims to comparable cases.

Run the shared corpus and the Experiment 05 workload mixes. Report paired end-to-end and phase timings against a fresh packed Lean run.

### 06.4 — Idiomatic Rust service and ownership alternatives

Use ordinary safe Rust, `Vec<u64>` and the standard library as the starting point. Allow direct updates where the producer guarantees validity. Let Rust ownership determine whether a checkpoint can be moved, borrowed or must be copied. An owned `Vec<u64>` in the required layout may need no conversion. Record this benefit without introducing a redundant copy. Keep reference counting optional.

Compare with 06.3 on identical inputs and observable obligations. Isolate changes in algorithm, representation and ownership where practical. If the matched implementation already expresses the idiomatic solution, keep one implementation and document where the two coincide.

### 06.5 — Findings and priorities

Report the three baselines together. Separate preparation and decoding, updates, reports and queries, archive maintenance and destruction. Include whole-pipeline time, build and edit measurements, memory and allocations where practical. Use untimed probes to investigate surprises, then repeat matched timings without instrumentation. Check that test code has not changed ownership or the measured algorithm.

Revisit the Lean findings on schedule construction, ownership, packed storage, padding and duplicate checks. Identify significant, negligible and unresolved factors. Estimate the remaining end-to-end benefit of each promising intervention relative to idiomatic Rust. Count improvements already supplied by ordinary Rust as useful negative findings.

Summarise the early verification check. Identify the relevant Lean specification, the remaining correspondence obligations and any toolchain incompatibilities. Leave the full verification study to Experiment 08.

**Review after 06.5 completed.** Proceed with external reports and snapshot retention. Defer SIMD and padding.

## Experiment 07 — Property-driven improvement and static selection in Rust

[Results and reproduction](experiments/07-rust-selection/report.md) cover borrowed decoding, snapshot reuse and a [fresh evaluation](experiments/07-rust-selection/report.md#073--fresh-evaluation). Borrowing avoided temporary ID vectors while preserving interval validation. Reusing storage also helped repeated external streams under default glibc. Raising allocator thresholds removed the reuse advantage. A fixed implementation matched the static choices overall. Reuse hurt audited scheduled scans.

Investigate, for example:
- Structured range/row producers versus general lists of positions. Construct properties such as bounds and distinctness rather than repeatedly discovering them.
- Ownership and lifetime: an early summary versus retaining an original or selectively archiving it; unique and shared storage. Consider the cost of moving or copying data elsewhere, not just the update kernel.
- Bounds-check elimination and alignment through layout, slice structure or restricted constructors. Check how much ordinary safe Rust already achieves. Consider a specialised unsafe implementation only where justified by measured benefit.
- Explicit operations such as saturating arithmetic, rotation, population count or wide arithmetic, and any representation or lowering gaps revealed by the baseline.

For each opportunity, retain:
1. An idiomatic or specification-oriented reference.
2. One or more useful derived implementations or explicit language mechanisms.
3. A description of the correctness preconditions and how the producer/caller establishes them.
4. Measured applicability and performance conditions, including the cost of establishing the properties.
5. Target/version-qualified evidence of the resulting code generation where needed.

Compare a simple fixed implementation, static choice and runtime check/dispatch only when useful. Prefer resolving the choice at build time or at a statically known call boundary when the necessary facts are available. Runtime selection is itself an optimisation with a cost: include validation, dispatch, fast-path frequency and fallback costs, and keep an unconditional baseline. Architecture or CPU-feature selection may be a worthwhile exception, especially when the benefit is large. Never execute a feature-specific implementation on an unsupported target.

Investigate how ordinary Rust types, constructors, lifetimes and concrete calls can preserve properties. Keep semantic properties distinct from empirical performance factors. In particular, ownership alone does not imply that a repeated-index transformation is correct, and a proven bound or alignment property does not automatically guarantee that the compiler eliminates a check.

Use performance models mainly to identify significant factors and propose interventions, not to construct a sophisticated runtime selector. Benchmark the complete change. Record decision regret against a reasonable fixed alternative and negative findings, not only absolute prediction accuracy. If a small improvement is not robust, retire it rather than accumulating unnecessary variants.

**Deliverable**

Report the supported findings, including a producer or caller change if warranted. There is no minimum number of improvements. Explain which findings arose from Rust-specific mechanisms and which reused reasoning from Lean. A well-supported conclusion that no additional variant is worthwhile completes this experiment.

## Experiment 08 — Lean specifications and verification of Rust implementations

The [detailed plan](experiment-08-rust-correspondence.md) and [results](experiments/08-rust-correspondence/report.md) cover three pieces. Lean proved the model equivalences. The executing Rust variants agreed on the specified observations across 7,500 cases. Two multiply malformed cases differed in diagnostic precedence. The [fault checks](experiments/08-rust-correspondence/report.md#faults-and-revisions) demonstrated why ordered IDs and acceptance both matter even with full cell traces.

1. **Borrowed decoding.** Prove that the materialised and borrowed Lean models describe the same ordered reports or reject the batch. Cover little-endian words, fragment grouping, ordering and malformed input. Record differences in diagnostic precedence separately.
2. **Once-only atomic updates.** Prove that a single set of marks spanning both fragments gives the same saturating updates as reading every occurrence from the original snapshot. Prove rejection before any write in the model and compose the interval results with decoding.
3. **Executable correspondence.** Compare the Lean specification with the actual Rust snapshot, owned and borrowed paths on the shared corpus and a bounded enumeration. Observe ordered IDs as well as acceptance and complete grids. Check that deliberately introduced faults are caught.

The [assurance record](experiments/08-rust-correspondence/report.md#cost-and-assurance) separates Lean proofs, Rust guarantees, source inspection and tested executions. The remaining gap includes the correspondence of the Rust iterator and its validation clone with the model, and the absence of cell writes on a failing Rust path.

## Experiment 09 — Compilation, artefact reuse and application evolution

[Results and reproduction](experiments/09-rust-evolution/report.md) cover all four pieces. In the [reserved evaluation](experiments/09-rust-evolution/report.md#reserved-evaluation), the cheapest qualifying build and the fastest implementation used different compiler settings. Recycled packet storage required an interface change. The existing Lean modules and oracle survived unchanged.

The [detailed plan](experiment-09-rust-compilation-and-evolution.md) separates two questions. Keep the application fixed for the compiler study. Return to ordinary release for the first comparison of the changed application so compiler settings cannot explain the effect of the revision.

### A. Compiler dependence and code-generation checks

1. **09.1 — Runtime target and build costs.** Compare Owned and Borrowed at equal compiler settings, then vary optimisation level. Find the cheapest qualifying clean and edit builds for each using the [README criterion](README.md#evaluation).
2. **09.2 — Implementation predictability.** Inspect IR and linked assembly for ID materialisation, first-visit updates and wrapping reduction. Challenge lightweight regression checks with contrasting builds and measurements. Freeze the findings and choices before B.

### B. Change the application

3. **09.3 — Recycled receive buffers.** Receive external packets in two deliveries through six reusable slots. Compare incremental materialisation with retaining the first delivery and borrowing the second. Keep the wire semantics and rerun the [08 correspondence checks](experiments/08-rust-correspondence/report.md).
4. **09.4 — Evidence after the revision.** Test A's predictions before retuning. Record which semantic proofs, Rust interfaces, executable specifications, performance findings, implementation choices and compiled artefacts survived. Measure repair costs and score revised choices on reserved workloads.

**Deliverable**

Report the compiler findings and the application revision separately. Identify which checks predicted a meaningful regression and which earlier work actually reduced the cost of implementing or validating the change.

### After Experiment 09

Keep the ordered-report, acceptance and cell observations together when changing producers. Reuse the existing proofs where the logical wire contract survives. Check buffer ownership and reconstruction separately. For the next application comparison, record delivery sizes and audit obligations, and include a placement control when identical loops have different timings. Keep the measured compilation target and per-caller costs visible before investing in compiler extensions or a selector.

## Experiment 10 — Reconstructing compiler optimisations in Rust

[Results and reproduction](experiments/10-rust-compiler-optimisations/report.md) cover all six pieces. Separate fragment loops and stride-one specialisation survived an equivalent edit. Equal-length slices removed one redundant check at explicit O3. Eliminating the final check required an additional assumption in the tested formulations. The small whole-stream saving did not justify maintaining unsafe code. A shared vector reduction saved text but its runtime effect reversed with placement.

The [detailed plan](experiment-10-rust-compiler-optimisations.md) asks whether keeping optimisation decisions in Rust limits the quality of the resulting grid implementation. Start with the recycled receiver from 09. Distinguish decisions observed in compiler output from new optimisations suggested by inspection.

1. **10.1 — Compiler evidence.** Compare MIR, LLVM IR and linked code at O0, O1, O2, O3 and Os. Identify each decision and a control that can reveal whether the compiler still has to discover it.
2. **10.2 — Wrapping reductions.** Reconstruct the accumulator structure of rectangle queries and check the modular arithmetic and remainder paths.
3. **10.3 — Borrowed traversal.** Compare chained and separate fragment loops. Observe the order actually consumed by validation and updates.
4. **10.4 — Validated bounds.** Test whether Rust can communicate the facts established by validation while preserving atomic rejection and once-only updates.
5. **10.5 — Scheduled scans and size.** Investigate stride-one specialisation and pursue a size optimisation if Os reveals a useful example.
6. **10.6 — Robustness.** Challenge promising reconstructions with equivalent edits and reserved workloads. Compare runtime, code size and maintenance effort with the original.

Report source expressibility and lowering reliability separately. Require a demonstrably better implementation under comparable conditions before concluding that Rust lacks a necessary mechanism. Record when the original source remains the best choice.

## Experiment 12 — Profile-guided improvement and code layout

**Results.** The [grid pilot](experiments/12-profile-guided-improvement/grid-report.md) recovered a PGO branch decision with a hint. Its benefit was small and placement effects were substantial. The [ripgrep study](experiments/12-profile-guided-improvement/application-report.md) found more value in skipping unnecessary work. The changes transferred to an output-heavy mix with little benefit from retraining. After backporting an overlapping upstream fix, the remaining source edits still saved 8.0% against the revised baseline.

The [detailed plan](experiment-12-profile-guided-improvement.md) asks whether profiles change where we spend effort and which decisions survive subsequent changes. Compare original and improved source with compiler PGO off and on. Keep post-link layout as a separate comparison.

1. **12.1–12.2 — Grid pilot.** Use the [known safe alternatives](experiments/10-rust-compiler-optimisations/report.md#what-the-evidence-supports) to calibrate profiling and investigate placement. Try BOLT if feasible. Report this pilot independently.
2. **12.3–12.4 — Existing application.** Profile ripgrep, bound the improvement session and score the frozen choices on independent requests. Record what we would have tried without profiling.
3. **12.5–12.6 — Durability.** Change workload and source separately. Identify the cost of stale choices, the benefit of retraining and the effort needed to preserve the useful source decisions.

## Experiment 13 — Profile-directed improvement in a long-running service

**Completed.** The [results](experiments/13-long-running-service/report.md) show why future service experiments should include continuous traces alongside repeated short trials. With TCP_NODELAY, clustering the same large replies raised median paired p99 by 13% without PGO and 9% with it. The socket change avoided a persistent delay but reduced headroom under load. Vary arrival spacing and pipeline depth before recommending a default.

The [plan](experiment-13-long-running-service.md) carries the source and compiler comparisons from 12 into Pelikan Segcache. A server can save work on one request while delaying another or holding memory for the lifetime of the connection.

1. **13.1 — Establish the service.** Calibrate a replayable open-loop workload and check replies, final state and client headroom.
2. **13.2–13.3 — Profile and improve.** Test at most two source opportunities. Compare the original and edited server with and without compiler PGO at common offered rates. Report client latency distributions, useful throughput and server memory.
3. **13.4 — Change the traffic.** Compare a burst with the same reads redistributed over time. Measure recovery on the same connections, then isolate the effects of retraining and any source repair.

## Experiment 14 — Replay real software evolution

**Completed.** In the [results](experiments/14-software-evolution/report.md), both policies kept both edits and shipped identical executables throughout. C avoided two reviews, paid more to set up and had to update a source check once. Only three upstream changes touched the edited files. Experiment 15 follows up in a separately frozen history where a caller stops establishing a precondition.

The [plan](experiment-14-software-evolution.md) extends Experiment 12's single backport into a chronological ripgrep replay. The main question is whether retaining executable alternatives and their supporting evidence earns back the extra work compared with maintaining successful edits directly.

1. **14.1–14.2 — Establish the comparison.** Freeze the history, workloads and budgets. Give both methods the same initial improvements. Keep future changes and reserve scores out of maintenance decisions.
2. **14.3 — Maintain the branches.** Advance upstream and both edited branches through 50 first-parent transitions. Track which code, assumptions and evidence survive, when upstream absorbs the work and which failures escape detection.
3. **14.4–14.5 — Account for the history.** Measure actual builds and reserved workloads at every revision. Report cumulative savings, effort, correctness and break-even execution volumes against upstream and between methods.

## Experiment 15 — When a caller stops establishing a precondition

**Completed.** The [plan](experiment-15-conditional-evolution.md) selects 30 other ripgrep changes around a real change to the metadata probe. In the [results](experiments/15-conditional-evolution/report.md), both maintainers recognised the broken assumption on a clean merge. The ordinary test suite passed on the wrong implementation. A reused differential check caught it at every affected state.

1. **15.1–15.2 — Qualify the shortcut.** Establish the local filesystem contract and measure the avoided calls. Give the two maintainers the same starting edit and separate evidence records.
2. **15.3 — Follow the dependency.** Replay the history, preserve the incorrect proposal for diagnosis, check the repairs, and compare recording an actual missing path at the probe.
3. **15.4 — Price the decision.** Compare cumulative benefit and the cost of repair against reverting. Both methods ran equivalent code. The default search retained a benefit while the relaxed search lost it.

## Experiment 16 — Repeated implementation switches

**Completed.** The [plan](experiment-16-switching.md) separates readiness from source retention. In the [results](experiments/16-switching/report.md), a Git commit and a retained patch both supported rapid activation when prepared in advance. Changing a flag on one executable gave similar readiness. A fresh run reversed the performance result. Crossing binaries and files traced the difference to the file population.

1. **16.1 — Find a crossover.** Qualify buffered and mapped reads on immutable directory snapshots and freeze a workload schedule independent of releases.
2. **16.2 — Price activation.** Measure source recovery, additional preparation, cache hits and actual fallback. Reuse verified deliveries for all methods.
3. **16.3 — Evaluate the choices.** Compare per-period and per-job selection with fixed strategies and account for extra builds and tests.

An open question is how to compare a fixed default and a rule learned elsewhere with a short calibration on the actual deployment snapshot. Include measurement costs and reserve both new data and independent copies of identical bytes. Check how long each decision remains useful.

## Experiment 17 — Can source optimisation replace compiler work?

**Completed.** The [plan](experiment-17-compiler-effort.md) separates the cheapest qualifying compiler configuration from the change in marginal benefit of compiler optimisation. The [results](experiments/17-compiler-effort/report.md) show why both measurements matter. The grid benefited more from raising O1 to release after borrowing, yet borrowing also made O2 sufficient for the aggregate objective.

1. **17.1 — Freeze source alternatives.** Compare original, improved and reproducibly derived Rust for three applications. Reanalyse the PGO observations from 12 separately.
2. **17.2 — Price compilation.** Time clean, unchanged and edited release builds. Check the actual linked executables and include replay costs in the decision.
3. **17.3 — Measure interaction.** Compare marginal effects in paired rounds, recording both absolute and proportional savings.
4. **17.4 — Search for qualifying pipelines.** Add O2 where O1 misses. Test sensitivity to the workload guarantee and physical placement.

## Experiment 18 — What is retained evidence worth?

**Completed.** The [plan](experiment-18-retained-evidence.md) crosses four maintenance issues with four cumulative information conditions. The [results](experiments/18-retained-evidence/report.md) show 32 correct submissions, with higher inference use for the proof-bearing groups and no consistent advantage in completion time.

1. **18.1 — Establish a reversal.** Check the cost of first visits versus snapshots on sparse and dense reports.
2. **18.2 — Separate conditions.** Freeze evidence, controls, independent hidden tests and the time budget before dispatch.
3. **18.3 — Collect independent submissions.** Run two randomised blocks of fresh sessions. Check what each maintainer actually opened.
4. **18.4 — Measure value.** Grade all patches and recover intermediate drafts. Separate time to correctness, further work, inference use and runtime.

Experiment 19 follows up with a caller change that the maintenance issue leaves implicit.

## Experiment 19 — When a caller quietly stops supplying a guarantee

**Completed.** The [plan](experiment-19-silent-preconditions.md) holds the release reference fixed while varying the evidence available. The [results](experiments/19-silent-preconditions/report.md) show that all 20 maintainers preserved both correctness and useful savings. All used a direct source comparison. None requested optional evidence.

1. **19.1 — Calibrate.** Check the time budget on two separate grid upgrades.
2. **19.2 — Validate the task.** Reproduce a faulty shortcut that passes ordinary tests and fails eight hidden comparisons. Check a similar release that preserves the assumption.
3. **19.3 — Observe evidence use.** Run two randomised blocks crossing the assumption note with the Lean source and add a retrieval group.
4. **19.4 — Measure maintenance.** Compare final submissions, rebuild intermediate drafts and trace filesystem work on a larger tree.

Next, test how much the ability to compare implementations line by line contributes. Vary reference structure and the availability of a short assumption note on a change farther from the affected consumer. Defer further retrieval tooling until the evidence shows a need.

## Common measurement and reporting requirements

Continue the strongest aspects of Experiments 01–05:

- Pin versions; record machine, CPU features, target, flags, allocator relevant settings, workload and checked artefact identity.
- Preserve deterministic correctness tests, edge cases and independent oracle outputs. Record exact domains and assurance status.
- Use paired/shuffled repeated trials and raw samples. A practical margin (e.g. the previous 5%) is useful for reporting but not a universal decision threshold.
- Use the old workloads for comparability. Reserve additional unseen Rust workloads or source revisions before tuning new choices; do not describe previously inspected results as independent held-out evidence.
- Keep input preparation, copying, validation, release and observation costs visible. Report both kernel and complete pipeline timing.
- Record generated code for representative cases and follow up anomalous results. Control code layout and host contention where feasible.
- Explicitly retain evidence of insignificance as well as significant effects and unresolved factors. Do not extrapolate across compiler versions, architectures or workloads without evidence.
- Prefer small scripts and normal repository structure. Reuse existing benchmark runners and data formats where this helps rather than imposing a new universal schema.
- Commit meaningful intermediate findings, including failures and negative results, with reproduction instructions and raw data. Avoid committing large regenerable build artefacts.

## Criteria for the series

Success is understanding which improvements already come naturally from Rust, which require explicit engineering, and which common Darlington mechanisms are worth building. In particular, look for a small set of transferable properties, explicit implementation choices, reusable semantic knowledge, trustworthy measurement conventions and inexpensive validation.

The result should remain an ordinary Rust application, with useful optimisation and verification artefacts that accumulate during development. Performance relative to Lean is informative, but this is not a language benchmark competition.
