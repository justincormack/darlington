# Experiment 11 — Which optimisation decisions can OCaml and OxCaml retain?

Completed in [five pieces](experiments/11-ocaml-oxcaml/report.md). The original plan follows. The [frozen choices](experiments/11-ocaml-oxcaml/NOTES.md) record the decisions made before testing reserved inputs.

## Aim

Can we express an efficient implementation, make its resource requirements
part of a separately compiled interface, and keep both properties through
a change of caller? Use the same activity grid as
[Experiment 10](experiments/10-rust-compiler-optimisations/report.md).
The interesting result may be identical machine code with a different
answer to **who catches the next mistake?**

Test three decisions with different lifetimes.

| Decision | Portable starting point | OxCaml hypothesis | Deliberate regression |
|---|---|---|---|
| Keep full-width sums unboxed across a call | Packed storage and an `int64` result | An unboxed result preserves the representation when the body is hidden | Route the result through a boxed helper |
| Keep a decoded view within a receive operation | Abstract view, scoped callback or direct loops | A locality requirement catches an escaping temporary | Save the view for the next refill |
| Reuse the grid when its previous state is dead | Private mutation and an explicit snapshot policy | A consuming interface catches use of an old handle | Keep an alias and inspect it after the update |

Treat a decision, its enforcement, the emitted code and its measured
value as four separate results. An optimisation enforced only by module
encapsulation or a test is still expressible. A compiler rejecting a
misuse can be valuable even if it saves no cycles.

## 11.1 — Establish the controls and port the service

Build three arms. Keep the portable code byte-identical between A and B.
Use the same driver, observable results and work boundaries in C.

| Arm | Source | Native compiler | What the comparison tells us |
|---|---|---|---|
| A | Portable OCaml | Upstream OCaml | What ordinary OCaml can achieve |
| B | Same portable OCaml | OxCaml | B versus A measures the entire toolchain change, including runtime and libraries |
| C | One extension at a time applied to B | Same OxCaml build and flags | C versus B measures the incremental value of the source change |

Within A and B measure the same source transformations against their
respective originals. Keep a competitive portable implementation for
each case. If C needs a new algorithm or interface, also try its nearest
portable equivalent in B. Compare the best practical versions separately
from the controlled contrasts. Use the earlier Lean and Rust results
as a map of decisions and obligations. Timings across different runs
cannot establish a language ranking.

Use isolated switches or equivalent reproducible environments. Prefer
an upstream version close to the pinned OxCaml base. Record version
skew, compiler revision, native backend, optimisation settings, target,
runtime, libraries, GC parameters and exact commands. The system
`ocamlopt` here reports 5.3.0 without Flambda. The
[OxCaml installation guide](https://oxcaml.org/get-oxcaml/) describes
a separate switch. Pin the resolved packages and revision. The
[project](https://oxcaml.org/) treats extensions as experimental.

First compile tiny positive and negative examples for each mechanism
below. Record which features, flags and libraries actually work together
on the chosen revision. Preserve expected failures and their diagnostics.
Use the ordinary native profile first. Add one more aggressive profile
only where it distinguishes a prediction. Flag names need not denote
equivalent pipelines across compilers.

### Common contract

- Use the [17 full traces](experiments/06-rust-grid/cases.jsonl), the
  [Python oracle](experiments/05-activity-grid/verify.py) and the
  [recycled replay](experiments/09-rust-evolution/replay.py). Replace
  the Rust observer with a small OCaml executable accepting the same
  hex input. Reuse the Lean executable and 7,505 batches for ordered
  reports, rejection, acceptance and intermediate cells. Keep first-error
  precedence separate as in [08](experiments/08-rust-correspondence/report.md).
- Match the [service](experiments/06-rust-grid/src/lib.rs) at dc47331.
  Eight rows, six intervals, little-endian unsigned 32-bit IDs, once-only
  saturating increments, sums and digest modulo 2⁶⁴. Preserve high bits,
  including in the test transport. Use a 64-bit host, zero-extend IDs
  and test 0xffffffff. Never narrow a cell to an OCaml `int`.
- Preserve scheduled stride zero, row and rectangle boundaries, two
  deliveries through six reusable slots, interval order and duplicate
  handling across fragments. Validate the entire interval before writing.
  Trace consumed IDs and cell writes in separate untimed builds following
  [10.3](experiments/10-rust-compiler-optimisations/events.py). Test a
  swapped traversal and a bad suffix after a duplicate.
- Check all three callers, pre-update samples, complete archives and
  digest order. Exercise checkpoint input separately from direct
  construction. The Lean proofs still concern the model. Record OCaml
  test coverage, type guarantees and manually maintained invariants.

Start with a clear `int64 array`, materialised IDs and ordinary mutable
updates. Keep a portable version with packed cells and separate fragment
loops as the main performance control. Share fixtures and code outside
the decision being tested. Keep safe bounds checks enabled. Include
the same simple stride-one branch in all arms as a control for a
transformation that should require no language extension.

## 11.2 — Separate storage from arithmetic and calling convention

**Prediction.** Portable OCaml can pack cells. The more revealing test
is whether a full-width intermediate crosses a separately compiled
boundary without allocating.

1. Compare `int64 array` with a statically typed, C-layout
   [Bigarray.Array1](https://ocaml.org/manual/5.3/api/Bigarray.Array1.html)
   of 64-bit integers in A and B. Count actual allocations on reads,
   writes and accumulation. If Bigarray access dominates, try a packed
   `Bytes` path before blaming the language.
2. Hold the packed input fixed. Sum each row and rectangle slice with
   a direct wrapping loop. Then pass each partial sum through a small
   separately compiled helper with a public signature. Include a build
   hiding the implementation from cross-module optimisation. Verify
   that a call remains. If necessary use a no-inline diagnostic. Vary
   calls at fixed words processed to distinguish per-call boxing from
   per-word boxing.
3. In C change just the accumulator and result boundary to the pinned
   [unboxed 64-bit type](https://oxcaml.org/documentation/unboxed-types/intro/).
   Include conversions at both ends. Then change storage to an unboxed
   array if supported. Try the crossed storage and result combinations
   where the API permits them. Record any inseparable changes.
4. Give portable OCaml the opportunity to fuse the consumer or use a
   reusable output slot. Charge the slot, writes and changed interface.
   Compare a readable scalar loop against four accumulators only if the
   generated dependency chain warrants it.

Use empty, short, offset, odd and overflowing inputs. Verify final sums
outside the timed loop. Inspect the call and callee, including boxing,
allocation slow paths, loads, bounds checks and packed operations.
Record bytes per stored cell, allocated words per call and per element,
and time per word. A packed payload alone says little about temporaries.

## 11.3 — Keep temporary views local

**Prediction.** Direct traversal may already eliminate the temporary.
Locality may matter more when a decoder and its client evolve separately.

Use the same retained first delivery and live second delivery throughout.
Compare materialisation, two direct loops over byte ranges, and a small
view record containing buffers, offsets and lengths passed to a consumer.
Keep packet storage and marks policy fixed. Count the retained payload
copy separately. An escaping result that genuinely needs the old bytes
must own stable storage before refill.

Under OxCaml compare inferred behaviour with an explicitly local view
and a consumer accepting it through its `.mli`. Use a forced local
allocation where supported. [Locality](https://oxcaml.org/documentation/stack-allocation/intro/)
can constrain escape. Establish separately whether the descriptor was
eliminated, stack allocated or heap allocated. Keep unbounded scratch
buffers out of the stack experiment.

Challenge both interfaces with two edits.

- Put the view in a long-lived cache or a stored closure. Require a
  valid non-escaping client to build first. Check whether the bad client
  is rejected for the intended reason, copies explicitly or compiles
  and later observes a refill.
- Extract the underlying buffer while the view is live, then refill
  and read it. A local descriptor alone may leave a globally allocated
  mutable payload accessible. Test the actual exposed operations. Try
  hiding the buffer and exposing only a fold in both languages.

Test unequal deliveries, empty fragments and repeated refills with
different contents. Distinguish protection of the descriptor, permission
to retain bytes and authority to mutate the backing store. Report any
copy shifted upstream or into a callback.

## 11.4 — Make the caller establish safe reuse

**Prediction.** Both languages can mutate private storage. The question
is which interfaces let an independent client use the wrong snapshot.

Compare a copying reference with a private mutable grid in both portable
arms. Add an unnecessary retained handle, move its last read earlier,
then require real retention. In C try a consuming update returning the
successor grid using [uniqueness](https://oxcaml.org/documentation/uniqueness/intro/).
Pass the same storage through explicitly. The [mode documentation](https://oxcaml.org/documentation/modes/intro/)
distinguishes uniqueness from automatic storage reuse. Verify that the
chosen handle and backing store actually carry the intended restriction.

| Caller | Required lifetime | Check |
|---|---|---|
| Early | Old sample consumed before mutation | No snapshot necessary |
| Required | Original available after each update | Use an opaque post-update observer with access to the original |
| Audit | Original grids from intervals 0 and 2 survive the stream | Consume both archives at the end and compare all cells |

A sample alone can be hoisted. Use the same opaque observer in all
arms to exercise genuine retention and select additional cells after
the update in the untimed check. Preserve archives even on rejection.
Separate reusing destination capacity from avoiding a payload copy.

Try retaining the old handle through a closure, exposing an alias to
the storage and consuming the handle twice. Test ordinary abstraction
and a scoped portable API before claiming a gap. Include a positive
successor-use control. A diagnostic about an unrelated unsupported
operation gives no evidence of protection. If the mode cannot be
expressed for the real grid, isolate the first failing boundary, keep
the small example and continue timing the safe portable alternatives.

## 11.5 — Test what survives a change

Move the reduction and view consumer behind separate interfaces.
Add a logging callback that first consumes a scalar immediately, then
requires storing a report for later. Keep the latter as a changed
lifetime contract. Score the cheapest correct repair in each arm,
including explicit copying, interface changes and new client obligations.
Re-run the misuse cases and inspect both kernels and whole streams.

Try OxCaml's [zero-allocation checker](https://oxcaml.org/documentation/miscellaneous-extensions/zero_alloc_check/)
on the reduction and the valid update loop with preallocated marks.
Record checker settings, exception coverage and any trusted externals.
Test a known escaping allocation as a negative control. Distinguish
ordinary and strict checking, conservative failures, local stack use
and external allocations. Do not silence a failure with an assumption.
Use the same dynamic allocation regression tests in all arms.

### Measurements and decision rules

- Start with the [10 development inputs](experiments/10-rust-compiler-optimisations/measure.py).
  Vary calls, grid width, density, delivery split and caller one at a
  time in the relevant kernel. Predict which resource costs scale with
  words, reports, calls or snapshots. Record negative results.
- Use paired shuffled trials on one pinned core with an idle sibling.
  Record raw samples, pressure, CPU, compiler flags and source and
  executable hashes. Keep input generation and harness I/O outside
  the stream. Charge receive, validation, preparation, copying, queries,
  observation and allocation. Separate one-stream latency from sustained
  throughput across many collections. Record GC settings, collections,
  promotion, elapsed batch time and variation. Avoid forced collections
  inside a stream.
- In untimed probes subtract harness overhead and use
  [GC counters](https://ocaml.org/manual/5.3/api/Gc.html) without
  double-counting promotion. Account separately for off-heap buffers,
  bytes copied, peak live storage and stack use where measurable.
  Include a long run or final drain to expose deferred reclamation.
  Inspect available compiler IR and actual linked disassembly. Check
  whether extra emission changes binaries. Repeat small or surprising
  effects under several placements as in 10.
- Reserve `(width, stride, queries, left)` of `(1009, 13, 2, 1)`,
  `(3072, 1, 4, 0)` and `(5887, 3, 1, 1)`. Cross scheduled, distinct
  and mixed traffic with Early, Required and Audit for 27 cases. Use
  balanced external deliveries. Freeze the best portable and extended
  choices, source hashes and predictions before opening them. Report paired ratios,
  individual losses and the effect of the edit. Use 5% as a reporting
  guide. Keep installation, discovery and repair effort separate from
  recurring clean builds, single-module edits and execution.
- For each decision report the simplest source, what the interface
  enforces, which bad clients it rejects, which compiler facts survive
  the hidden boundary, allocation and copy counts, runtime, code size,
  maintenance burden and confidence. If B already wins over A and C
  adds nothing, attribute the improvement to the toolchain comparison.
  If C rejects a real misuse at the same cost, record an assurance gain.
  If A matches C only by fusing modules or narrowing the API, record
  that trade-off explicitly. A failed formulation remains unresolved.

Commit each piece with its aim, results, conclusion and any revision
to later work. On starting, retain sources, small build and replay
scripts, expected compiler failures, selected code excerpts and raw
measurements under `experiments/11-ocaml-oxcaml/`. Keep the existing
grid and oracles intact. Defer C stubs, compiler modifications, generic
selection infrastructure and a wider language survey until a measured
gap justifies them.
