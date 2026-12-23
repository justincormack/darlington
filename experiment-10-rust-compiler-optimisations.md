# Experiment 10 — Reconstructing compiler optimisations in Rust

[Results and reproduction](experiments/10-rust-compiler-optimisations/report.md) cover all six pieces. The [decision record](experiments/10-rust-compiler-optimisations/NOTES.md) identifies the predictions frozen before evaluation.

## Aim

Does keeping optimisation decisions in readable Rust materially limit
the quality of the implementations Darlington can produce? We expect
a small gap for application code. Seek evidence both for that expectation
and for a consequential counterexample.

Answer three questions separately for each case.

1. **Expression.** Can Rust state the decision and the facts that justify it?
2. **Lowering.** Does that source reliably produce comparably efficient
   IR and machine code? How much work must the compiler rediscover?
3. **Retention.** Is the reconstruction worth maintaining through edits,
   given its complexity, proof obligations and measured benefit?

Use the [activity grid](experiments/06-rust-grid/src/lib.rs) at `b621d33`
and the [Experiment 09 evidence](experiments/09-rust-evolution/report.md).
Leave register allocation, scheduling and ordinary instruction selection
to the backend. Record build times where convenient. Neither compilation
speed nor closing the O1–O3 timing gap is the objective.

Keep ordinary Cargo builds working. Use small private builds and retain
the source variants or reproducible patches. Defer a new compiler,
transformation framework and general linking infrastructure. Commit each
piece separately with its aim, evidence, conclusion and any resulting
change to the next piece.

Apply the [correctness and measurement protocol](#correctness-and-measurement)
throughout. Reserve the final workloads before inspecting any new builds.

## 10.1 — Establish what the compiler did

Start from the Borrowed service with the recycled receiver, fresh snapshots
and one stream per call. The 09 compiler study used resident packets.
Recheck its predictions on the recycled path and use resident packets or
Owned as controls when they clarify a specific effect. Keep the application
context primary.
An isolated kernel can expose a decision or remove it by changing
inlining, alias information or the available constants. Record discrepancies.

Before inspecting new output, list the predictions below and mark which
came from 09. For each subsequent idea, record the observation that
suggested it before implementing it. This lets us judge the value of
inspection as a discovery method.

Generate MIR, LLVM IR and linked disassembly at O0, O1, O2, O3 and Os
with the [pinned Rust toolchain](experiments/06-rust-grid/rust-toolchain.toml).
Use release-derived profiles with LTO off, 16 codegen units and identical
target, CPU features, overflow checks, debug assertions, panic strategy
and incremental settings. Record effective commands for both crates.
Keep ordinary Cargo release as a separate application reference. It
changes several settings relative to the controlled matrix.

Follow the actual call path through generic instances, inlining and
outlined helpers. Capture relevant optimisation remarks where available.
Use pass dumps or a targeted pass-disabled build if attribution is
uncertain. Record the first stage at which the decision is visible and
the evidence for the responsible transformation. An opcode alone cannot
identify a pass.

Reuse the [09 emission procedure](experiments/09-rust-evolution/emit.py)
and inspect the actual timed executables. Extra emission changed the
ordinary release binaries in 09. Record hashes for each artefact and
cross-check the hot path if the inspection build differs. Save annotated
excerpts and reproducible locations, leaving full dumps in ignored storage.

Choose a few consequential decisions. For each, specify the expected
observable change, its correctness conditions and a way to detect its
absence. Label a proposed improvement beyond anything observed in the
compiler as a separate hypothesis. For example, 09 found residual bounds
checks, so removing them may be a new optimisation.

### How to test a reconstruction

First express the observed decision fairly literally in safe Rust. Then
simplify the source while checking whether the structure survives. Try
a small number of alternatives, including a caller or representation
change where warranted. Keep a control that changes one decision at a time.

| Source | Normal optimisation | Relevant optimisation suppressed or reduced |
|---|---|---|
| Original | Establish the reference decision and cost | Check whether the decision disappears |
| Reconstruction | Test recovery at identical backend settings | Check whether the source carries the decision independently |

The right column is informative only when the intervention affects the
original as predicted. If both versions lose the decision, they may
share a compiler dependency. If both keep it, the intervention has not
isolated that dependency. A lower optimisation level changes many passes.
Report it as a weaker diagnostic when a selective intervention is
impractical. State any collateral changes or unresolved attribution.

Compare the loop and control-flow structure, dependency chains, calls,
traversals, allocations, checks, loads and stores, vector operations and
remainder paths. Inspect relevant IR attributes and assumptions, including
alignment, aliasing and arithmetic overflow. Allow equivalent encodings,
register choices and schedules. Record structural recovery and measured
performance separately. Equal timings alone cannot establish reconstruction.

## 10.2 — Wrapping reductions in rectangle queries

Start with [`sum_words`](experiments/06-rust-grid/src/reduction.rs)
and its [row and rectangle callers](experiments/06-rust-grid/src/lib.rs).
In 09 the rectangle reduction vectorised at explicit O3 and ordinary
release. O1 and Os lacked that signal. Identify the actual accumulator
count, vector width, finishing reduction and tail on this build.

Compare the original fold with a scalar loop and an explicit reconstruction
using independent accumulators and chunking or unrolling as indicated by
the IR. Try explicit SIMD only if it resolves a remaining question.
Compare with auto-vectorisation under exactly the same permitted features.
Enforce target prerequisites and cover the scalar tail.

Justify reassociation by addition modulo 2⁶⁴. Consider a small Lean lemma
relating the chosen partition and recombination to the original fold.
Test empty, short, odd, overflowing and offset slices, including lengths
around every chunk boundary. Check row and rectangle totals as well as the
isolated reduction. Retain the original fold if it already suffices.

## 10.3 — Traversing two borrowed fragments

Follow [`positions` and `apply`](experiments/06-rust-grid/src/borrowed.rs)
through validation and the [mark loop](experiments/06-rust-grid/src/idiomatic.rs).
The [09 iterator edit](experiments/09-rust-evolution/report.md#stable-and-conditional-findings)
raised mean distinct-report update time from 119 to 148 µs under explicit
O3 while leaving ordinary release near 80 µs. Determine which fragment
transition logic, iterator state and calls remain at each stage.

Compare the chained iterator with separate fragment loops, sharing a
loop body where possible. If justified, expose the two fragments directly
to the consumer. Hold validation and marking policy constant. Validate
both fragments before any write, use one mark set across the pair and
reset it only between intervals.

The [08 observer](experiments/08-rust-correspondence/observe.rs) reads
`positions` separately from the update. Keep the decoded sequence as an
observation. In an untimed build, also trace the IDs actually consumed
by each traversal. Check both against the ordered sequence on acceptance
and the validation prefix through the first invalid ID on rejection.
Inject a fragment swap in a disposable copy to confirm the observation
can catch it. Recheck split pairs, empty fragments, retransmissions and
unequal deliveries through the recycling boundary.

## 10.4 — Communicating validated bounds

Use the best-understood traversal from 10.3. Separate the validation
required by the contract from repeated checks on marks and cells. Locate
each check and its failure path, including out-of-line helpers. A check
that moved out of `apply` can still execute once per ID.

First try safe restructuring. Then try a private validated representation
if a meaningful gap remains. Its constructor must establish that every
ID is in range. Consumption must traverse the same immutable words and
use cell and mark storage of the validated length. Prevent reuse with a
shorter grid. Explain how the interface enforces each fact and which
facts the optimiser can exploit. Count the cost of constructing and
consuming the representation, including any rematerialised IDs.

Keep the [atomicity and first-visit obligations](experiments/08-rust-correspondence/report.md#082--once-only-updates-and-atomic-rejection).
Test the last valid index, the first invalid index, `u32::MAX`,
duplicates before a bad suffix and recovery in the following interval.
Trace cell writes in the untimed build and require none on rejection.
An unchanged final grid alone cannot exclude writes followed by rollback.

Consider a small encapsulated unsafe primitive only for a measured
limitation with independently established safety obligations. Document
all invariants, allowed construction paths, mutation and invalidation.
Use applicable dynamic checks as additional evidence. Stop at the safe
version if the obligations cannot be discharged. Decide here whether
there is evidence for a reusable primitive or a better way to communicate
semantic properties.

## 10.5 — Scheduled scans and size

Inspect the [strided scan](experiments/06-rust-grid/src/idiomatic.rs).
If useful, compare the general implementation with a contiguous path
selected for stride one. Identify whether the compiler already performs
that specialisation. Preserve stride zero as an empty scan at the caller
and saturating increments on every path. Include stride one explicitly
in development timings, alongside general strides, strides exceeding
the width and streams that change stride. Charge the guard, fallback
and code growth. Avoid a family of per-stride implementations.

Pursue one size-oriented decision only if Os exposes a meaningful
example, such as shared cold code or outlining. Measure the affected
functions and helpers together and report linked text size and any
runtime trade-off. Record why a case was dropped if inspection finds
little to reconstruct.

## 10.6 — Robustness and architectural conclusions

Apply a small equivalent source or caller edit to each promising
reconstruction and its control. Compare the evidence and repairs needed.
Freeze the retained variants and their predictions before the final
evaluation. Keep the simpler original when extra source buys no useful
control, reliability or performance.

### Correctness and measurement

- Run each variant through relevant Rust tests and the [09 replay](experiments/09-rust-evolution/replay.py).
  Preserve ordered reports, structural rejection, interval acceptance,
  intermediate cells and full service outputs. Keep first-error strings
  as separate observations under the 08 diagnostic contract. Distinguish
  Lean model proofs, Rust guarantees, source inspection and tested runs.
- Use the [series measurement conventions](darlington-rust-experiment-series.md#common-measurement-and-reporting-requirements).
  Compare original and derived source at matching levels. Inspect all
  five levels for retained cases. Time representative kernels and full
  streams at levels that distinguish the hypotheses, including the
  optimised reference. Explain any omissions. Keep both isolated costs
  and the cost of establishing properties in the complete pipeline.
- Treat all 09 inputs as development data. Keep allocator, retention,
  delivery split and caller matched. Record target, compiler, CPU, flags,
  source and binary identities, raw samples and code sizes. Use the
  [placement control](experiments/09-rust-evolution/placement.py) for
  small or surprising differences. Compare several placements without
  selecting favourable addresses. Report effects that change sign.
- Reserve `(width, stride, queries, left)` of `(897, 1, 3, 0)`,
  `(3329, 7, 5, 1)` and `(6655, 2, 2, 0)`. Cross scheduled, distinct and
  mixed traffic with Early, Required and Audit for 27 balanced-delivery
  cases. Use the even split for external traffic. Keep these out of
  tuning. Follow the [09 sampling method](experiments/09-rust-evolution/study.py)
  with five preliminary and nine estimation rounds, paired and shuffled.
  Report the median and second and eighth ordered ratios of reconstruction
  to original at matching settings. Treat 5% as a practical reporting guide.
  Report per-case losses even when aggregate performance is similar.

### Classify two independent properties

Choose one expression category. Record all supported lowering labels,
including the tested profiles and edits. Give the evidence and confidence
for each judgement.

| Source expressibility | Meaning |
|---|---|
| Natural | Ordinary readable Rust captures the decision. |
| Explicit | Deliberate restructuring, duplication, specialisation or unrolling is needed. |
| Primitive-assisted | A specific intrinsic, layout facility or justified abstraction is needed. |
| Inadequate | A consequential gap meets the counterexample criteria below. |
| Unresolved | The investigation could not establish an adequate expression or isolate the cause. |

| Lowering reliability | Meaning |
|---|---|
| Stable | The target structure survives the tested configurations and edits. |
| Profile-dependent | It requires particular compiler settings. |
| Recognition-dependent | The compiler must rediscover the decision. |
| Fragile | Incidental source changes alter the important structure. |
| Unresolved | The available comparisons do not isolate the dependency. |

Require a concrete better implementation under equivalent semantics,
ABI, target features and backend conditions before classifying Rust as
inadequate. Show that the gap matters for runtime, size or another stated
objective, survives repeated measurements and placement controls, and
persists across reasonable Rust formulations. Give a credible explanation
of the missing capability. Distinguish limitations of this compiler,
phase ordering and heuristics from a language limitation. A failed rewrite
alone leaves the question unresolved.

A small standalone LLVM IR or assembly witness is worthwhile if it
settles such a case. Keep its calling boundary comparable and account
for integration overhead. Avoid general infrastructure for a single
example. Require evidence of a continuing need before proposing a
persistent lower-level artefact.

### Deliverables

Create `experiments/10-rust-compiler-optimisations/` when work starts.
Retain readable variants, assumptions, scoped proofs and tests, generation
and comparison scripts, selected remarks and excerpts, raw observations
and reproduction instructions. Include negative results and unexplained
differences. Summarise each attempted reconstruction in the report.

| Decision and discovery evidence | Rust expression and remaining differences | Expression / lowering | Correctness and confidence | Runtime and size | Maintenance and disposition |
|---|---|---|---|---|---|
| One row per case | Include prerequisites and alternatives tried | Classify separately | State the assurance boundary | Kernel and application | Include the equivalent edit and repair cost |

Record one-time discovery, implementation and verification effort separately
from recurring checks. Include source complexity, duplication, safety
obligations and whether a simpler formulation survived. Identify ideas
found by inspection beyond the candidates listed in this plan.

Conclude which decisions ordinary source can retain, which depend on
compiler recognition, and which gaps have a demonstrated cause. Recommend
source transformations, small primitives, regression checks or lower-level
artefacts only where the evidence warrants them. Finding that the original
source suffices in every examined case is a useful result.
