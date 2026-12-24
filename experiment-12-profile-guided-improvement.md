# Experiment 12 — Profile-guided improvement and code layout

**Completed.** The [grid pilot](experiments/12-profile-guided-improvement/grid-report.md)
covers 12.1–12.2. The [ripgrep report](experiments/12-profile-guided-improvement/application-report.md)
covers 12.3–12.6, including the workload shift and overlapping upstream
change. See also the [decisions before scoring](experiments/12-profile-guided-improvement/NOTES.md)
and [reproduction check](experiments/12-profile-guided-improvement/audit12.py).

## Aim

Can runtime evidence tell us **where to spend a small improvement budget,
what to change in source and when to reconsider it**? Measure the value
of the decision as well as the resulting implementation. A profile that
persuades us to leave a hot loop alone can save useful work.

Use two settings. The Rust grid is a calibration case with known
alternatives and placement sensitivity. An existing Rust application
tests discovery and maintenance. Publish the grid findings independently.
Keep [Experiment 10's source-first conclusion](experiments/10-rust-compiler-optimisations/report.md#what-the-evidence-supports)
open to revision if a consequential compiler decision resists reconstruction.

Before examining a profile, write down the region and change we would
try from source and earlier evidence alone, including the option of doing
nothing. Record the expected limiting cost and what would change our
mind. After profiling, revisit that choice. If a cheap prior alternative
differs from the selected one, keep it as a control. A faster final
program alone cannot show how much the profile helped us choose.

## Comparisons shared by both studies

| Arm | Source | Compiler profile |
|---|---|---|
| A | Original | Off |
| B | Original | Trained on original |
| C | Frozen source decision | Off |
| D | Same source as C | Trained on that source |

Use the same training requests and multiplicities for B and D. Collect
each profile separately. The source session can use richer observations
than rustc, including request classes, phase costs and allocation counts.
Record which observations actually affected a decision.

For elapsed time report paired ratios B/A and D/C for the benefit of
PGO, C/A and D/B for the source decision, and D/A for the combined
result. Compute the interaction `(D/C)/(B/A)` within each paired round.
Below one means PGO reduces time proportionally more on the changed
source. Inspect the absolute effects and variability before describing
complementarity or conflict. Keep a hints-only control if hints are
attempted. If C combines a hint and a rewrite, measure the rewrite alone
too. An unchanged C is a valid finding. Avoid timing duplicate binaries.

Separate three kinds of input before tuning.

- **Training** supplies profiles and targeted observations. Define weights
  in logical requests. Record actual runs, bytes, work per class, startup
  and warm-ups. A rare class can dominate cost.
- **Development** supports decisions, diagnostics and retries. Keep a
  short log of rejected ideas and stop when the budget is spent.
- **Evaluation** uses untouched inputs. Freeze source, training manifests,
  build recipes, profiles, executable identities, predictions and scoring
  before measuring. Any subsequent exploration is a labelled follow-up.
  Keep correctness fixtures out of the training profile directory.

## 12.1 — Calibrate Rust PGO on the grid

Start from Darlington `dc47331`. Reproduce the [single Borrowed build](experiments/10-rust-compiler-optimisations/matrix.py)
with the recycled receiver, fresh snapshots, one stream, default allocator,
rustc 1.99.1, explicit O3, LTO off and 16 codegen units. Keep target,
features, panic strategy, checks, linker and all other settings fixed.
Generate private copies and keep the application unchanged outside
the selected transformations. Check source hashes against 10. Use a
separate output directory so the historical results remain intact.

Follow the [rustc instrumentation workflow](https://doc.rust-lang.org/rustc/profile-guided-optimization.html).
On the planning host rustc reports LLVM 23.1.1. The system
`llvm-profdata` reports 19.1.7. The default stable toolchain has a matching
tool today. The numbered rustup toolchain lacks the component.
Prefer `llvm-tools-preview` on the pinned toolchain. Resolve the tool
under its sysroot, record both versions and verify a round trip.

1. Use an explicit Cargo `--target x86_64-unknown-linux-gnu` in **every**
   arm. Capture verbose rustc invocations. Pass `-Cprofile-generate`
   through target Rust flags with a fresh absolute directory for each
   source, configuration and mix. Keep host build scripts separate.
2. Run only the training manifest. Check exits and digests, raw file
   creation and nonzero counts for expected hot functions. Merge with
   `llvm-profdata merge`. Inspect counts with `llvm-profdata show`.
   Retain totals and representative covered and uncovered sites.
3. Rebuild from the identical source with `-Cprofile-use` and the absolute
   merged path. Save missing or inconsistent profile diagnostics. Resolve
   unexplained gaps in hot code before scoring. Check build commands,
   linked sections and absence of new raw output on a smoke run.
   Time only final executables free of collection instrumentation.

### Workload and decisions

Use the [10 development shapes](experiments/10-rust-compiler-optimisations/measure.py)
for training and diagnostics, dividing concrete cases before use. Start
with these target proportions by stream. Use the same widths, query
counts and caller proportions in each class. Include all three callers.
Pair step one with a non-unit step at each width. Vary only class
weights between the two training runs.

| Mix | Stride-one scans | Other scans | Distinct external | Mixed external |
|---|---:|---:|---:|---:|
| Primary | 60% | 10% | 20% | 10% |
| Contrast | 10% | 10% | 20% | 60% |

The [driver](experiments/06-rust-grid/src/main.rs) runs three extra
iterations per invocation. Count them in training. Use equal-length
invocations with sufficient repeats to dilute hex parsing and startup.
Check the profile for harness dominance. Keep the established stream
clock for scoring. Use phase times from ordinary binaries alongside
counts of stride, fragment size, rejected intervals and audit copies.
Inspect the cost of the common case and its fallback.

Start with `base`. Choose between the safe split traversal with common
slice length (`equal`), the stride-one guard (`dense`) and their combination
(`joined`) using measured phase shares and [10's evidence](experiments/10-rust-compiler-optimisations/variants.py).
Compare the choice with simply keeping `joined`. Credit the prior work.
Attempt at most one new source reconstruction, such as outlining a
rare path or using [cold_path](https://doc.rust-lang.org/std/hint/fn.cold_path.html),
`#[cold]` or an inlining hint where PGO changes an important boundary.
Keep a reachable fallback, atomic validation and duplicate handling.
Never convert frequency into a safety precondition.

Compare remarks, [LLVM branch metadata](https://llvm.org/docs/BranchWeightMetadata.html),
calls, loops, vector operations, block order and linked text. Check
whether a hint was ignored or already implicit. Separate direct evidence
of a compiler decision from a plausible explanation. Hash additional
emission builds separately and inspect the actual timed binaries.

Reserve new `(width, non-unit stride, queries, left)` tuples
`(1237,13,2,1)`, `(3583,7,5,0)` and `(5633,3,1,1)`. For each tuple
and caller run both scan strides plus distinct and mixed reports
generated with the non-unit stride and balanced deliveries. This gives
36 cases. Divide class weight equally among its nine cases. Changing
the scan weights then leaves the width and query distributions fixed.

Freeze A–D, B retrained on the contrast mix and any post-link candidates
from 12.2 before measuring the reserve. Score the primary mix, then
apply the contrast weights to the same observations. Compare B with
the retrained B under both weightings. This reweighting tests sensitivity
on common cases. Reserve independent shifted inputs for the larger
application.

Check every source with the existing Rust tests, [oracle](experiments/10-rust-compiler-optimisations/evidence.py)
and [event checks](experiments/10-rust-compiler-optimisations/events.py).
Adapt the observer to the chosen traversal, including a base traversal
with the scan guard. Check ordered IDs, rejection before writes,
intermediate cells, diagnostics and archives. Run complete service traces and digest checks on each
timed executable, including post-link outputs. A separate observer
build only checks its own paths.

## 12.2 — Isolate placement and try post-link layout

Reuse the [four linker-note lengths](experiments/10-rust-compiler-optimisations/layout.py)
of 4, 20, 36 and 52 bytes on the known Early scans with eight queries
at widths 2,305 and 4,095. Start with A and B. These are diagnostics. Recompute
actual hot-loop addresses modulo 16, 32 and 64, normalised instructions,
branch targets and query and stream times. Verify code equivalence before
calling a difference placement-only. Collapse duplicate placements.
Report the spread and any ranking reversal. Never select the best offset.

Try [LLVM BOLT](https://github.com/llvm/llvm-project/tree/main/bolt)
on this x86-64 Linux host. At planning time perf is installed and BOLT
is absent from PATH. Check the installed version's documentation and
actual event support at execution. Allow one setup attempt and one
fallback profile method. Do not build a toolchain for this pilot.

- Preserve ELF symbols and request final-link `--emit-relocs` for function
  reordering. Check `.symtab`, `.rela.text` and BOLT's diagnostics. Match
  any additional linker requirements on both sides. Measure any effect
  of these prerequisites against the original build separately.
- Prefer user-space cycle samples with branch stacks on the exact parent
  binary and convert with `perf2bolt`. If unavailable, try supported
  sample-only conversion or BOLT instrumentation of a disposable copy.
  Record method, sample coverage, skipped functions and stale warnings.
  Keep paths and caches separate. Synthetic build-ID notes can collide
  across variants, so identify parents by full hash and verify attribution.
- For each tested parent compare the unchanged parent with its rewritten
  child. Freeze one reorder policy. Record actual function and block order,
  splitting, text and file size, hot addresses and any instruction changes.
  Start with A, then B if feasible. Use training requests and a fresh
  matching profile for **each** parent, including changed placements.
  Score the primary build on reserved inputs after freezing. Only claim
  reduced placement sensitivity if multiple starting placements were tested.

A BOLT gain measures the incremental effect of that rewrite. PGO can
change both instructions and placement, so these differences do not
identify a percentage of PGO attributable to layout. Use counters
where available to investigate a specific hypothesis. Report a blocker,
null result or unresolved cause and continue to 12.3.

## 12.3 — Find the expensive work in ripgrep

Use [ripgrep 15.1.0](https://github.com/BurntSushi/ripgrep/tree/af60c2de9d85e7f3d81c78601669468cf02dabab)
at `af60c2de9d85e7f3d81c78601669468cf02dabab`. Its
[Cargo workspace](https://github.com/BurntSushi/ripgrep/blob/15.1.0/Cargo.toml)
includes traversal, filtering, search and printing, with tests and an
ordinary release profile. A user-visible request can exercise several
of those boundaries. Start with the locked release build, default
features, one search thread and the same pinned Rust as the pilot.
Record dependencies, compiler flags and allocator. Keep source patches
against the pin in the experiment directory. Keep the checkout and
generated corpus outside Git.

Use a local, read-only source tree from [Rust 1.85.0](https://github.com/rust-lang/rust/tree/4d91de4e48198da2e33413efdcd9cd2cc0c46688).
Record archive and file hashes, extraction and exact paths. No network
access belongs in a request. Before profiling, partition whole subtrees
into training, development and reserved groups, balancing approximate
file and byte totals. Check for duplicate contents crossing partitions.
Assign distinct query sets too. Plan five groups up front, for training,
development, the initial comparison, the workload shift and the source
revision. Subdivide training into primary and shifted requests. Freeze
the manifests and generation rules before comparing alternatives.

| Request class | Example work | Primary | Shift |
|---|---|---:|---:|
| Selective search | Fixed strings with few hits across many files | 60% | 15% |
| Pattern search | Regex with counts across source files | 25% | 25% |
| Output-heavy search | Frequent matches with paths and line numbers | 15% | 60% |

These are experimental mixes, with no claim about actual user traffic.
Choose literal and regex families on primary training data. Include misses,
small-file trees and larger files. Hold the query semantics for each
class fixed through the shift. Use separate primary and shifted reserves
with comparable sizes. Check the realised distributions after scoring.
If the corpus cannot support comparable partitions, revise and freeze
the design before tuning.

Measure fresh process launch through exit with warm file cache, a fixed
working directory, locale, ignore policy, configuration, output flags
and sink. Charge traversal, formatting and writes. Use an ordinary
redirected sink for timing and separately capture full output under the
same explicit formatting and buffering options. Check output volume.
Keep the command, path order and filesystem stable. Avoid terminal
heuristics. Report cache preparation and I/O separately. This scopes
the result to local single-threaded search.

Run upstream tests and differential checks against the pinned reference.
Compare exit status, stdout and stderr including no-match and error
cases. Preserve ordering where promised. If traversal order is unspecified,
define and check an order-independent comparison that preserves paths,
positions and multiplicity, retaining ordered fixtures too. Include
Unicode, invalid bytes, ignored and binary files, empty and long lines,
and output errors where relevant. Use independent expected outputs
for touched semantics. Add scoped proofs only for a specific obligation.

### Prioritisation and effort

Start with a sampling profile per training class on A, then check B to
see what the compiler already handles. Separate user code, libraries,
kernel work and waiting. Check sample count and overhead. If sampling
is blocked, record the limitation and use coarse timings plus a targeted
counter. Never interpret instrumented elapsed time as the baseline.

Rank up to three regions. For a disjoint fraction `f` of elapsed time
and local speedup `s`, the optimistic time saving is `f × (1 − 1/s)`
before added costs. Check the estimate against end-to-end measurements.
CPU sample share needs a separate elapsed-time justification. Avoid
adding overlapping inclusive costs. For specialisation, estimate saved
work on eligible requests less dispatch, preparation and fallback costs.
Use static selection if the caller establishes the condition. Count
allocations, copies, argument classes or branch behaviour only where
they could change the decision. State which evidence was discarded.

## 12.4 — Spend a bounded source improvement budget

Allow **two opportunities, at most two implementations per opportunity
and one integration attempt**. Count a hint as an implementation.
Record inspections, attempts, tests, benchmark time and repair effort
separately from collection, clean builds and execution. Stop early if
the remaining plausible saving is small relative to noise or risk.

Pursue one compiler decision worth making explicit and one opportunity
across a source boundary if supported by evidence. Examples include
hoisting a repeated conversion, sharing storage or specialising a
caller. Do not require either category to yield a patch. Prefer safe,
readable changes. For each, state the observation, predicted effect,
alternative, semantic conditions and regression test before measuring.
Preserve rejected patches or short explanations. Choose on development
data using whole-request effects, per-class losses, memory and text size.

Freeze A–D and any material ablation. Run the reserved comparison.
If the pilot established a viable BOLT workflow, prioritise A and the
deployment candidate with and without BOLT. Extend to all four parents
only if practical. Keep repetition and correctness coverage ahead of
additional variants. If A and the candidate differ on multiple axes,
their BOLT results alone cannot isolate a source interaction.

## 12.5 — Change the distribution

Keep the revision fixed. Predict which decisions should transfer and
what observations would trigger review. Carry forward the original
frozen binaries. Separately retrain B and D on shifted training
requests with the original sources. Reconsider C using the
new observations, allowing one repair or switch to a retained alternative.
If changed, test that source both without PGO and with its own new
profile. Refresh BOLT from the appropriate parent and distribution
where already in scope.

Freeze **all** these choices before opening the shifted reserve. Evaluate
them together in paired rounds so the cost of stale choices, benefit
of retraining and benefit of source revision are distinguishable.
Also reweight the initial reserve to estimate how much of the change
in ranking follows from class proportions alone. Keep this diagnostic
separate from performance on the new inputs.
If inspecting shifted results prompts another repair, require a fresh
reserve for that claim. Report decisions still useful, correct but
costly, recoverable by reselection, requiring edits or newly exposed.

## 12.6 — Change the application

Return to the primary distribution. Before inspecting comparative
timings, pin one modest upstream change touching a chosen region or
its caller. If none is tractable, use an equivalent refactor of that
boundary with a stated maintenance purpose. Keep a separate primary
reserve for this comparison and run the old and new revisions on it.
Verify each revision against its own observable contract. Separate
legitimate changes in output or work from optimisation effects.

Reapply the decision and record patch conflicts, assumption changes,
tests retained or added, repair attempts and fresh measurements. Repeat
A–D against the new baseline. Regenerate profiles by default. Only try
old compiler data as a separate diagnostic when supported, reporting
mapping warnings and lost coverage. Never feed stale binary samples
to a different executable. Record what survived for workload summaries,
source choices, correctness evidence, compiler profiles and linked layouts.

## Measurement and deliverables

- Pin a core, monitor its sibling and host pressure and retain noisy
  trials with explanations. Follow [10's paired protocol](experiments/10-rust-compiler-optimisations/measure.py)
  with 14 shuffled rounds, five warm-ups discarded and nine retained.
  Report medians, second and eighth order statistics, class results
  and losses beyond 5% as a reporting guide. Include absolute latency,
  throughput where meaningful, text size and peak memory. Separate
  profiling and hardware counter runs from uninstrumented timing.
- Compute each round's weighted time per request from the frozen mix
  **before** dividing variants. Also show individual cases. Keep batch
  length and process lifetime explicit. [11's reversal](experiments/11-ocaml-oxcaml/report.md#reserved-comparison)
  warrants a second run length when deferred costs are plausible.
  Repeat surprising changes across placements before attributing them.
- Commit each standalone piece with aim, predictions, results, conclusions
  and any revision to later work. Under `experiments/12-profile-guided-improvement/`
  keep a standalone grid report and separate application report, small
  scripts, patches, tests, manifests, raw observations and selected code
  excerpts. Keep bulky regenerable inputs and profiles outside Git.
- For each material choice link the observation and uncertainty to the
  source revision, alternatives, correctness conditions, measured effect,
  limits and review trigger. Preserve the chain from source, dependencies
  and build flags through training executable, requests, profile, final
  executable and any post-link child. Record hashes, commands, versions,
  diagnostics and concise profile summaries. A profile never proves a
  precondition.

Conclude which compiler decisions could be recovered, which additional
changes profiling suggested, how the choices interacted with PGO and
layout, and what survived each change. Compare the final prioritisation
with the initial unaided choice. Recommend tooling only for repeated,
demonstrated costs. Leave a general profiler, selection framework and
profile database out of scope.
