# Darlington — Rust experiment series

## Brief for Codex

Extend Darlington from Lean to Rust. Read the [project README](README.md) and Experiments 01–05, especially the [activity-grid report](experiments/05-activity-grid/report.md) and its negative results. Treat optimisation as persistent development work alongside the standard compiler.

The main question is **which parts of the improvement workflow transfer between languages, and which depend on the semantics, representations and compilation mechanisms of a particular language?**

Start from the existing activity grid, whose behaviour, workload, source revisions and performance observations are already documented. Use ordinary Rust idioms and a competitive reference. Keep ordinary Cargo builds working without Darlington-specific tooling. Develop small reusable tools only when a recurring requirement becomes apparent.

Complete Experiment 06 in five separately committed pieces. Review the baseline results before deciding which parts of Experiments 07–09 to pursue. Keep significant intermediate findings and negative results in the record.

## Questions to carry forward

- How much value can Darlington add beyond a straightforward idiomatic Rust application?
- What improvements are already natural in Rust because it has unboxed representations, explicit ownership and native operations?
- Which opportunities from Lean disappear, and which remain or become more important?
- Can we use properties and proofs to justify source-level changes and cheap static selection in Rust?
- Can Lean remain a common semantic and verification environment without imposing a runtime dependency or special build system on Rust applications?
- Can we preserve source transformations, choices, evidence and negative findings across changes?
- How cheaply can a conventional compiler lower explicit source-level improvements?

## Experiment 06 — Matched Lean/Rust activity grid

[Results and reproduction](experiments/06-rust-grid/report.md) cover all five pieces. The [fresh evaluation](experiments/06-rust-grid/report.md#fresh-evaluation-065) identifies external report decoding and audit allocation as candidates for review. Experiment 07 followed up both. Experiments 08 and 09 remain provisional.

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

Investigate a shared semantic boundary without requiring an entire verified Rust frontend or a new language.

Prioritise the little-endian ID decoder used by [the borrowed implementation](experiments/06-rust-grid/src/borrowed.rs). Start with the mapping from four bytes to a 32-bit position and its conversion on the measured 64-bit target. If tractable, extend to concatenating two fragments and checking every ID before any write. Keep framing errors, interval rejection, cross-fragment duplicates and saturation distinct in the specification. Explicitly record which of those obligations the chosen check covers. Keep the wrapping fold from 06 as a smaller fallback.

### A. Reuse and extend the existing semantic specifications

Keep the mathematical/reference model and existing Lean theorems where appropriate. Define the Rust implementation's observable interface, inputs, preconditions, integer semantics and permitted effects. Reuse the conditional equivalence and range/history arguments where applicable. Identify exactly which assumptions are already covered by Rust's safe interface and which are additional obligations.

Extend the shared 06.1 corpus and rerun its differential checks between the Lean reference and Rust implementations. Distinguish that evidence from a proof about the actual Rust code.

### B. Try one concrete correspondence mechanism

Evaluate a tractable mechanism for relating implementation to specification. Possible starting points:
- A small cross-language executable specification and generated test vectors.
- Fixed-width equivalence checking of a source/IR expression against its model (with explicit mapping and integer semantics).
- A suitable existing Rust verification tool or a small semantics/model supporting a proof about the selected implementation.
- A narrow native-operation boundary with separate functional and memory/ABI obligations.

Prefer an existing tool where suitable; discover its actual supported Rust subset and toolchain requirements before choosing it. A full Rust semantics, whole-program verification, custom verifier or verified compiler is out of scope for this initial series. For unsafe code, add relevant dynamic validation where available (e.g. Miri on compatible code), edge cases and safety reasoning, but do not count tests or sanitisation as proof.

State whether the result is a proof about a mathematical model, a verified transformation of source/IR, a proof about actual machine code, a checked contract, or differential evidence. Record the remaining trusted components and semantic gaps. Do not count a theorem about a separately written model as verification of Rust without a justified correspondence. No unproved assumptions or admitted theorems should be presented as established verification.

Measure the cost of constructing and checking evidence where practical. Try a small source revision, such as changing a stride, length restriction, representation or retention condition. Identify what survives, what needs a local proof repair, and what must be revalidated.

**Deliverable**

Show how one Rust implementation can reuse Lean semantic knowledge. Provide a checked correspondence for a small fragment if feasible. Otherwise document the verification boundary and the most promising next step.

## Experiment 09 — Compilation, artefact reuse and application evolution

Start from the clean, cached and edit measurements recorded during Experiment 06. Compare the idiomatic baseline with borrowed decoding in single-implementation builds. Include the cost of retaining experimental variants separately. Track whether the external path still avoids allocating ID vectors. Use both sparse and dense traffic and keep allocator policy, release order and batch size fixed across compiler comparisons.

Apply the [README compilation criterion](README.md). Set the runtime target from the ordinary idiomatic Cargo release build on a fixed workload mix. Specify the acceptance margin and build-cost metric before varying compiler settings. For each correct implementation, find the cheapest measured compilation configuration that meets the same runtime target. Report when none qualifies. Compare clean and representative edit costs separately so savings from flags can be distinguished from savings due to source changes.

### A. Compiler dependence and code-generation checks

Compare ordinary reference and optimised Rust at fixed compiler settings first. On selected meaningful kernels, compare a modest matrix of optimisation levels (at least O1, O3 and size optimisation where appropriate; O0 only diagnostically). Use ordinary Cargo/rustc controls, concrete interfaces and separate compilation when useful. Record effective flags and target features. Start without cross-unit LTO for measurement isolation and report the ordinary release profile separately. Do not silently conflate per-crate settings with generic code instantiated elsewhere.

Capture available intermediate artefacts (Rust source, MIR if supported/useful, LLVM IR and assembly). Introduce lightweight regression checks for meaningful structural properties of critical kernels, e.g. the absence of a particular indirect call, allocation or redundant check, or presence of an appropriate target operation. Avoid exact assembly snapshots as a general solution; verify that a structural property is meaningful for the selected compiler/target and complement it with benchmarks.

Separate clean and incremental build costs, CPU/wall time where feasible, compiler/code-generation and linker costs where the standard tools provide credible measurements, object and executable size. Record limitations of attribution. Hold stable dependencies cached for representative edit tests. If the improvement has no measurable effect on ordinary build time, report that honestly.

Compare an ordinary Cargo release configuration against a selectively compiled/assembled variant only if there is enough code to make the experiment informative. No rustc changes are required. Avoid creating many tiny crates merely for policy control.

### B. Change the application

Use one or two realistic source/workload revisions, drawing on the activity grid's external reports, query patterns and audit retention. Preserve the previously measured version and make revisions incrementally. Prioritise a producer that must recycle its receive buffers before consumption finishes, or an audit reader that outlives a batch. Charge any copying or extra storage needed to preserve the original behaviour. Include scheduled scans as a control for allocator-dependent regressions.

Record:
- Which implementations remain valid.
- Which semantic properties or safety obligations are invalidated.
- Which performance findings are stale, and which still apply.
- Which selection decisions change.
- Which compiled artefacts and checks can be reused.
- The human/agent effort required to repair them, where observable.

Keep normal Cargo builds working. An improvement tool may generate or configure committed source and build inputs, but the application should not require it for ordinary development.

**Deliverable**

Report which semantic, implementation, performance and native artefact claims survived the revisions. Extract only recurring conventions and tools. Defer general infrastructure until a demonstrated need exists.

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
