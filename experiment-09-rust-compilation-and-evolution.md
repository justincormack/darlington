# Experiment 09 — Rust compilation and application evolution

[Results and reproduction](experiments/09-rust-evolution/report.md)

## Two questions

1. **Compiler predictability.** Which improvements survive cheaper
   compilation, and which generated-code properties give useful warning
   of a regression?
2. **Application evolution.** When the producer must recycle its receive
   buffers, which parts of the earlier work can we still use, and how
   much does it cost to recover the rest?

Use the [Rust series measurement conventions](darlington-rust-experiment-series.md#common-measurement-and-reporting-requirements).
Keep the application at `9e1e281` fixed throughout A. Begin B with the
ordinary release profile, even if A finds a cheaper build. This gives
each question a separate comparison. Run the four pieces below as
separate commits with aims, results, conclusions and reproduction steps.

## A. Compiler predictability

### 09.1 — Set a runtime target and measure build costs

Use the [activity grid](experiments/06-rust-grid/src/lib.rs) and compare
two concrete builds, each with one implementation reachable. Owned
materialises ID vectors. Borrowed reads both fragments in place. Both
validate before writing, mark first visits and use fresh snapshots. Keep
the direct producer, one stream per call, allocator settings, release
order, target and instrumentation the same. Record which sources are
compiled and which generic instances reach the executable. Measure the
build cost of retaining all controls separately.

Start with ordinary Cargo release for both sources. Then cross both with
`opt-level = 1`, `3` and `"s"` with LTO explicitly off and the same
codegen-unit setting. Keep the ordinary profile as a distinct reference.
Record effective rustc invocations for the library and binary. Use O0
only to diagnose an unexplained difference. Try selective compilation
only if a measured hot path and the build costs justify it.

Use the 27 [previously evaluated cases](experiments/07-rust-selection/NOTES.md)
as a known workload mix with the one-stream policy above. Remeasure
the reference because 07 used eight-stream batches and 08 extracted
the ID iterator. Weight cases
equally. Record scheduled, distinct and mixed results by caller, along
with the aggregate. Include the cost of decoding, validation, mutation,
reporting, queries, archive consumption and release. Inspect setup and
update separately. Check outputs before timing and every timed digest.

Apply the [compilation criterion](README.md#evaluation) with these
decisions fixed before measuring.

- Use ordinary Owned release as the runtime reference. For each paired
  round divide the candidate's mean time per stream by the reference
  mean. Follow 07's five preliminary and nine estimation rounds. Qualify
  a correct build if the eighth ordered estimation ratio is at most
  1.05. Flag noisy boundary cases and individual workload regressions.
- Rank qualifying builds by median wall time over five clean builds.
  Rank representative edit builds separately. Include Cargo startup,
  compile and link. Report CPU time, peak memory, object and executable
  sizes and credible phase timings where available. Mark unavailable
  attribution explicitly. Retain ties and failures to qualify.
- Follow the [06 build study](experiments/06-rust-grid/builds.py) with
  fresh targets, immediate unchanged rebuilds and the same equivalent
  wrapping-fold edit on both sources. Record incremental settings and
  which units actually rebuilt. Time evidence generation separately.

Report the source effect at equal flags, the flag effect within each
source, and the cheapest qualifying build for each. A faster service
with no reduction in compilation cost is a useful result.

### 09.2 — Explain and challenge the generated code

Inspect the selected operations in MIR where useful, LLVM IR and linked
assembly. Locate the actual callers after inlining. Relate each inspection
build to the timed binary by source, flags and symbol or call site. If
extra emission changes the binary, check the linked hot path again.

| Operation | Prediction and check | Independent control |
|---|---|---|
| [Borrowed decoding](experiments/06-rust-grid/src/borrowed.rs) | No growing per-report ID vector in the borrowed path. Inspect allocation and growth calls reachable from decoding. | Compare Owned and a disposable change that collects the IDs. Count allocation requests and bytes on identical sparse and dense input. |
| [First-visit updates](experiments/06-rust-grid/src/idiomatic.rs) | The two fragment traversals should lower to direct word reads. Check for residual iterator calls and repeated bounds checks inside the update loop. | Compare the [08 equivalent iterator edit](experiments/08-rust-correspondence/compare.py) and the actual update phase. Record remaining bounds checks and measure their effect before treating them as regressions. |
| [Wrapping reduction](experiments/06-rust-grid/src/reduction.rs) | Test whether the fold and its equivalent edit yield vector accumulation at each level. | Match IR to linked code and query-heavy timings. Recheck code placement if rankings change. |

Keep a small automated check only after demonstrating what it detects
and why it matters. Exercise a known positive and a contrasting case.
Scope checks to the operation, target and profile. A missing symbol or
unresolved indirect call requires inspection. Do not count it as evidence
of absence. Marks and snapshots allocate legitimately. Preserve short
annotated excerpts, commands and binary identities. Avoid exact assembly
matches, whole-binary allocator counts and permanent compiler assumptions.

Finish A with a table of stable, profile-dependent and unresolved findings.
Freeze the build choices and checks to carry into B before changing the
producer.

## B. Application evolution

### 09.3 — Receive two deliveries through the same six slots

[Experiment 07](experiments/07-rust-selection/report.md) kept all packet
bytes resident. Replace that caller with a receiver that lends six packet
buffers at a time. For external traffic the second delivery overwrites
the same six slots before any interval may run. The last delivery remains
readable until processing finishes. Scheduled traffic fits in one
delivery. Give the service no access to the original replay fixture.

Keep the [08 wire and update contract](experiment-08-rust-correspondence.md).
Either fragment can appear in either delivery, including both in one.
Preserve per-tag arrival order, structural rejection before any interval,
and interval rejection before any cell write. Retain the old distinction
between rejection and the first diagnostic string. An invalid suffix
in delivery two must not commit a valid prefix from delivery one.

Compare two eligible implementations under that lifetime.

1. **Owned receiver.** Append decoded IDs into owned per-tag buckets as
   deliveries arrive. Finish framing checks before applying any report.
2. **Partially borrowed receiver.** Preserve the first delivery's bytes
   in caller-owned storage and borrow the second in place. Test whether
   the original word iterator and update path can be reused unchanged.
   Document the smallest interface change needed to accept both sources.

Expect the cost of preserving the first delivery to scale with its byte
count. Include a first-heavy and a second-heavy split of the same ID
sequence so total ID count and the work of updating cells stay fixed.
Use the original resident caller as a historical control only. Reproduce
the lifetime conflict in a disposable safe Rust example and retain a
short explanation of the compiler diagnostic. No unsafe lifetime
extension. Preallocate or reuse buffers under the same policy on both
paths. Time receipt, copying or materialisation, processing and teardown.
Report bytes retained, peak live storage and allocation traffic separately.
Exclude only common fixture generation and hex transport.

Replay the [08 comparison](experiments/08-rust-correspondence/compare.py)
through the new receiver, preserving the old oracle and corpus. Check
ordered IDs, interval acceptance and all intermediate cells independently.
Add cases with both fragments before replacement, split pairs, empty
fragments, cross-delivery duplicates, unequal packet lengths, stale bytes
after a short refill and a malformed final packet. Overwrite slots with
distinct contents and test a deliberately faulty reconstruction. Keep
the full service traces for queries, checkpoints and archives. Record
any gap between the model of a complete wire and its reconstruction
from successive loans.

### 09.4 — Assess what survived

Repeat the known mix under ordinary release. Use the new Owned receiver
as the eligible reference in B. Test A's chosen builds and checks
unchanged before repairing them. Rerun the small profile matrix where
a choice no longer qualifies. Account for repair and revalidation time.
Keep the original 09.1 target visible as a historical comparison.

Reserve the following `(width, stride, queries, left)` combinations
throughout development in A and B. Use
`(641, 17, 2, 0)`, `(2689, 5, 6, 1)` and `(7169, 2, 1, 0)`. Cross the
three report modes with Early, Required and Audit. Freeze the revised
implementation and profile choices before timing these 27 new cases.
Compare them with eligible fixed alternatives and report regret and
per-group reversals. Compute regret as the selected mean time divided
by the best eligible fixed mean on the same mix, minus one. Keep the original choices' scores alongside any
revisions. Do not tune against these final results.

Record a verdict for each earlier claim or artefact. Distinguish what
remains valid from what was actually reused. Show the evidence before
and after the change, the repair, and its one-time and recurring costs.

| Earlier work | What to establish after the change |
|---|---|
| Lean semantic proofs | Do identical ordered bytes still reach the model? Identify any new reconstruction obligation and whether proof sources or imports changed. |
| Rust interfaces | Which signatures and lifetime guarantees survive? Which callers must own additional data, and for how long? |
| Executable specifications | Which oracle, vectors and adapters ran unchanged? Which new failure modes required extra observations? |
| Performance evidence | Which phase costs and allocation explanations still predict the result after charging receipt and retention? |
| Implementation choices | Does borrowing still pay for its extra storage? Which of A's build choices still meets the target? |
| Compilation artefacts | Which Lean modules, Cargo units, objects and linked outputs were reused, rebuilt identically or changed? Use build logs and hashes to separate these outcomes. Do the structural checks still apply? |

Conclude with the smallest set of checks and artefacts worth maintaining.
Keep ordinary Cargo builds usable independently of the study. Defer
general infrastructure and a second application change until the evidence
from this revision is available.
