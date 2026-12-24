# Experiment 18 — What is retained evidence worth to a fresh maintainer?

**Completed.** [Results and recommendations](experiments/18-retained-evidence/report.md) ·
[Reproduction and audit](experiments/18-retained-evidence/reproduce.md)

## Aim

Separate the value of a runnable reference, formal properties and
historical performance observations when changing a small, already
optimised Rust component. Use the external interval update from the
activity grid in Experiments 07–08, extracted into one public function.
The starting component validates a delivery before applying a saturating
increment on the first visit to each cell. Compare it with the earlier
snapshot implementation. Only final cells and acceptance are public.

## Freeze the comparison

Use four information conditions, each cumulative.

| Group | Files added |
|---|---|
| A | Optimised Rust, ordinary tests, new API smoke tests and issue |
| B | Executable original Rust snapshot implementation |
| C | Property notes and checked Lean sources for the original model |
| D | Decision history, failed changes and development measurements |

Give each cell two fresh, separate agent runs. Each sees exactly one
issue and one condition, with no history, sibling outputs, acceptance
tests or feedback. Randomise 32 jobs in two balanced blocks. Use the
same Codex installation, settings, workspace policy, issue wording and
110 second hard budget per session. Run at most three in parallel.
Use opaque temporary directories outside the repository. This is
procedural isolation. Check the actual command records for leakage.
Do not use agent self-assessments to decide success.

| Change | Expected opportunity |
|---|---|
| Uniform increments, sparse reports | Keep the first-visit optimisation |
| Per-visit corrections | Drop the equal-payload assumption |
| Producer now provides distinct IDs | Remove duplicate bookkeeping |
| Uniform increments, dense reports | Reconsider the cost of first visits |

Sparse and dense issues differ only in workload. Use development data
to establish the direction of the crossover before dispatch. Check the
new implementations on other inputs after submissions close.

## Scoring

Freeze independent tests and timing controls before dispatch. Compare
acceptance and every output cell with a specification, including invalid
suffixes, repeats where legal, overflow, empties and corrected readings.
Report results per issue and repetition. Include failures and timeouts.
Time from CLI launch to a correct final file, using the last observed
write, and to turn completion. Charge failures the full budget for
a restricted mean. Record token counters including cached inputs,
commands and observed revisions. Token use measures inference volume.
Do not invent a price per token.

Measure unnecessary work through edited lines within the same issue,
extra delivered rewrites, and retained redundant scratch on the
distinct-only contract. Review faulty retention separately from slow
correct code. Benchmark correct submissions against frozen marked,
snapshot and simple specialised controls where applicable. Use nine
shuffled paired rounds after warm-up per geometry, one pinned CPU and
two unseen geometries per issue. Flag a material regression at a median
ratio above 1.10 against the named applicable control in both geometries,
with at least seven losses per geometry. Also report the direct contrast
against retaining the old strategy whenever semantically valid.

Inspect differences across tasks before pooling. Eight attempts per
group are a pilot. Treat adjacent group comparisons as evidence about
these bundles on this maintenance task. Never infer a universal value
for proofs or an incremental effect of a file the maintainer did not
use. Report preparation and validation costs separately.
