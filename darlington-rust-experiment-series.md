# Darlington — Rust experiment series

## Brief for Codex

Extend Darlington from Lean to Rust. Read the project README and Experiments 01–05, especially the final activity-grid report and its negative results. Continue treating optimisation as persistent development and improvement work, not as a project to replace the standard compiler.

The main question is **which parts of the improvement workflow transfer between languages, and which depend on the semantics, representations and compilation mechanisms of a particular language?**

Start from the existing activity grid, whose behaviour, workload, source revisions and performance observations are already documented. Use Rust idiomatically rather than transliterating Lean or deliberately handicapping the reference. Keep ordinary Cargo builds working without Darlington-specific tooling. Develop small reusable tools only when a recurring requirement becomes apparent.

The following is a research sequence, not a commitment to implement all four experiments in one session. Complete the matched baseline first, report it, and use the results to prioritise the remaining pieces. Keep each experiment and significant intermediate result separately committed.

## Questions to carry forward

- What improvements are already natural in Rust because it has unboxed representations, explicit ownership and native operations?
- Which opportunities from Lean disappear, and which remain or become more important?
- Can we use properties and proofs to justify source-level changes and cheap static selection in Rust?
- Can Lean remain a common semantic and verification environment without imposing a runtime dependency or special build system on Rust applications?
- Can we preserve source transformations, choices, evidence and negative findings across changes?
- How cheaply can a conventional compiler lower explicit source-level improvements?

## Experiment 06 — Matched Lean/Rust activity grid

**Priority: do this first.** Establish trustworthy comparisons and find the interesting remaining opportunities before introducing new optimisation tooling.

### A. Start at the reduction boundary

The previous alignment results turned out to be sensitive to machine-code placement. Make a small reduction harness before doing an end-to-end port.

Compare:
- The existing C general and aligned reductions from Experiments 04–05.
- An idiomatic Rust reduction on valid `&[u64]` using explicit wrapping semantics.
- A Rust reduction over an arbitrary byte slice, handling little-endian representation, length and alignment correctly, where that matches the existing byte interface.
- An optional explicit target-feature/SIMD or unrolled alternative only if the ordinary Rust code leaves a meaningful opportunity.

Use identical inputs and results, and clarify which comparisons include parsing, conversion, call-boundary or dispatch overhead. Where practical place callable Rust and C kernels in the same executable, with fixed boundaries and shared storage. Never fabricate a typed Rust slice from an unaligned byte address. A typed aligned slice and a general byte slice have different preconditions; do not treat them as interchangeable.

Inspect release assembly, compiler-generated vectorisation, bounds checks, scalar tails, code size and actual pointer alignment. Compare different row lengths, offsets, reuse counts and working-set sizes. Preserve the earlier placement controls: record hot loop addresses, repeat sensitive comparisons after relinking or controlled placement changes, and include a negative control. Distinguish instruction-sequence effects, data alignment and code placement. Do not claim a microarchitectural explanation without evidence.

### B. Port the service faithfully, then idiomatically

Implement the activity grid as an ordinary small Cargo project using stable Rust and a pinned compiler. Prefer the standard library initially. Use a simple, strong packed reference based on `Vec<u64>` and ordinary safe Rust, not boxed elements. Retain a clear reference semantics for the scheduled and external cases. Where practical, also compare a shared-storage implementation to Lean's copy-on-write behaviour, e.g. `Arc` plus an explicit copy-on-write mechanism. Do not force reference counting into the idiomatic Rust baseline simply to match Lean.

Keep the observable behaviour of Experiment 05:
- Eight-row grid, logical widths including odd widths, six intervals, deterministic full-width initial values including saturation edges.
- Scheduled disjoint scans; delayed/retransmitted arbitrary reports count each position once per interval.
- Reject an out-of-bounds interval atomically, even if a duplicate precedes the invalid ID.
- Saturating cell increments, wrapping row and rectangle sums, and accurate archived pre-update states.
- The same wire format, initial-state rules, query shapes, retention obligations, digest and phase boundaries.

Compare actual output cells, every acceptance flag, row and rectangle sum and archived value against the existing reference or the independent Python oracle, not just final digests. Check edge cases and deterministic random cases. An optional slow clear Rust specification may help differential testing.

Compare the initial port with the final Lean packed implementation (and boxed Lean only as contextual evidence). Run the same workloads, including scheduled and mixed external reports, early and retained originals, and direct production vs conversion of a checkpoint. Include full pipeline time, not just hot kernels. Distinguish a change in language from a change in algorithm, representation or ownership model. If equivalent phases cannot be isolated, record that limitation.

### C. Characterise remaining opportunities

Measure preparation/decoding, updates, queries, archive maintenance, destruction, memory and allocations where practical. Record which properties actually affect cost, which were insignificant within tested conditions, and which remain unknown. Investigate surprising results with IR/assembly or instrumentation, followed by matched timing controls. Ensure instrumentation does not itself change ownership or materially change the timed algorithm.

The earlier Lean work suggested that packed representation, avoiding materialised schedules, producer validity, ownership and direct reductions mattered; padding and per-input distinctness checks were often unprofitable. Treat these as hypotheses to re-evaluate in Rust, not assumptions to bake into every baseline.

**Deliverable:** a reproducible Rust baseline and matched comparison, with a shortlist of worthwhile Rust improvements and their estimated impact. If the idiomatic baseline already captures most of the benefit of an earlier transformation, record that as a successful negative result.

## Experiment 07 — Property-driven improvement and static selection in Rust

Pick a small number of opportunities from Experiment 06 where measurements show a significant potential benefit. Do not repeat the entire Lean suite mechanically.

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

**Deliverable:** two or three well-investigated opportunities, including at least one meaningful producer/caller change if available. State which arose from Rust-specific mechanisms and which used the same reasoning as the Lean experiments.

## Experiment 08 — Lean specifications and verification of Rust implementations

Investigate a shared semantic boundary without requiring an entire verified Rust frontend or a new language.

Start with a small, worthwhile function or transformation from Experiments 06–07. The scheduled update, saturation operation, range/offset property, or a small low-level reduction are natural candidates.

### A. Reuse and extend the existing semantic specifications

Keep the mathematical/reference model and existing Lean theorems where appropriate. Define the Rust implementation's observable interface, inputs, preconditions, integer semantics and permitted effects. Reuse the conditional equivalence and range/history arguments where applicable. Identify exactly which assumptions are already covered by Rust's safe interface and which are additional obligations.

Maintain a shared test corpus and differential checks between the Lean reference and Rust implementations. Distinguish that evidence from a proof about the actual Rust code.

### B. Try one concrete correspondence mechanism

Evaluate a tractable mechanism for relating implementation to specification. Possible starting points:
- A small cross-language executable specification and generated test vectors.
- Fixed-width equivalence checking of a source/IR expression against its model (with explicit mapping and integer semantics).
- A suitable existing Rust verification tool or a small semantics/model supporting a proof about the selected implementation.
- A narrow native-operation boundary with separate functional and memory/ABI obligations.

Prefer an existing tool where suitable; discover its actual supported Rust subset and toolchain requirements before choosing it. A full Rust semantics, whole-program verification, custom verifier or verified compiler is out of scope for this initial series. For unsafe code, add relevant dynamic validation where available (e.g. Miri on compatible code), edge cases and safety reasoning, but do not count tests or sanitisation as proof.

State whether the result is a proof about a mathematical model, a verified transformation of source/IR, a proof about actual machine code, a checked contract, or differential evidence. Record the remaining trusted components and semantic gaps. Do not count a theorem about a separately written model as verification of Rust without a justified correspondence. No unproved assumptions or admitted theorems should be presented as established verification.

Measure the cost of constructing and checking evidence where practical. Try a small source revision, such as changing a stride, length restriction, representation or retention condition. Identify what survives, what needs a local proof repair, and what must be revalidated.

**Deliverable:** a concrete example of reusable Lean semantic knowledge supporting a Rust implementation, preferably with a checked correspondence for a small fragment if feasible; otherwise a documented, honest account of the verification boundary and promising tools.

## Experiment 09 — Compilation, artefact reuse and application evolution

Once useful Rust improvements exist, examine the cost of selecting and maintaining them. Revisit the original compilation aim, but avoid measuring artificial full rebuilds as representative of development.

### A. Compiler dependence and code-generation checks

Compare ordinary reference and optimised Rust at fixed compiler settings first. On selected meaningful kernels, compare a modest matrix of optimisation levels (at least O1, O3 and size optimisation where appropriate; O0 only diagnostically). Use ordinary Cargo/rustc controls, concrete interfaces and separate compilation when useful. Record effective flags and target features. Start without cross-unit LTO for measurement isolation and report the ordinary release profile separately. Do not silently conflate per-crate settings with generic code instantiated elsewhere.

Capture available intermediate artefacts (Rust source, MIR if supported/useful, LLVM IR and assembly). Introduce lightweight regression checks for meaningful structural properties of critical kernels, e.g. the absence of a particular indirect call, allocation or redundant check, or presence of an appropriate target operation. Avoid exact assembly snapshots as a general solution; verify that a structural property is meaningful for the selected compiler/target and complement it with benchmarks.

Separate clean and incremental build costs, CPU/wall time where feasible, compiler/code-generation and linker costs where the standard tools provide credible measurements, object and executable size. Record limitations of attribution. Hold stable dependencies cached for representative edit tests. If the improvement has no measurable effect on ordinary build time, report that honestly.

Compare an ordinary Cargo release configuration against a selectively compiled/assembled variant only if there is enough code to make the experiment informative. No rustc changes are required. Avoid creating many tiny crates merely for policy control.

### B. Change the application

Use one or two realistic source/workload revisions, drawing on the activity grid's external reports, query patterns and audit retention. Preserve the previously measured version and make revisions incrementally. Consider a new producer, changed report semantics, or a different distribution of queries/retention obligations.

Record:
- Which implementations remain valid.
- Which semantic properties or safety obligations are invalidated.
- Which performance findings are stale, and which still apply.
- Which selection decisions change.
- Which compiled artefacts and checks can be reused.
- The human/agent effort required to repair them, where observable.

Keep normal Cargo builds working. An improvement tool may generate or configure committed source and build inputs, but the application should not require it for ordinary development.

**Deliverable:** a small change/revalidation study with a clear distinction between semantic, implementation, performance and native artefact validity. Extract only recurring conventions and tools; defer any general optimisation database, automatic proof architecture or agent harness until a demonstrated need exists.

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

For the first Codex session, prioritise **Experiment 06**, with an initial 07 comparison if time permits; stop to review the baseline before building verification or compiler tooling. If a promising verification boundary emerges naturally, a tiny exploratory 08 example is welcome. The remaining experiments should be adjusted based on measured findings rather than treated as a rigid implementation plan.

## Criteria for the series

Success is understanding which improvements already come naturally from Rust, which require explicit engineering, and which common Darlington mechanisms are worth building. In particular, look for a small set of transferable properties, explicit implementation choices, reusable semantic knowledge, trustworthy measurement conventions and inexpensive validation.

The result should remain an ordinary Rust application, with useful optimisation and verification artefacts that accumulate during development. Performance relative to Lean is informative, but this is not a language benchmark competition.
