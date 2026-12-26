# Experiment 26 | Pilot registration

Host clock 2026-12-26 11:50:24 UTC after plan commit 18605b2. Bound initial
task and harness work to 15 minutes, generator and screening setup to another
10, two independent alternative seed packets at 180 s each. Cap the pilot
including native work at 30 minutes. Allow 40 minutes after freeze for scored
collection, four one-core jobs at a time, plus analysis. Record elapsed
authoring windows separately from machine costs and inference. Core pool
0–3 on Ryzen 7 255, siblings 8–11 monitored. Experiment 27 uses 4–7.
Use Rust 1.99.1, x86-64 host CPU, opt-level only varied, one codegen unit,
panic abort, overflow checks and debug assertions off, no LTO or incremental.
Only safe standard Rust in candidates. Measure the entire request against
an independently implemented oracle. Provisional 5% margin. Pilot seed 17.
Require a family spread over 5% and a local improvement over 5% on at
least one class confirmed on seed 19. Otherwise retain the negative control.
No gate on a successful hybrid or estimator. Classify without rankings.
All times include index creation, each batch and returning owned results.
Resource cap 64 MiB live heap growth from request start, including output.

## Frozen scored study

Use one primary conventional seed per named family (source files) and the
first independently authored source per family in the two seeds archives
for sensitivity. Keep deficient, missing or invalid seeds visible. Search
K = 1, 2, 4, 8 and ALT false/true plus inline never/always if the source
supports them. Unsupported settings stay missing. No generator knowledge is
needed in the agent-only comparison. Hold out bucket and merge, selected
and columns from any calibration of a policy. No model is fit. The structural
rule prefers dense indexing over hash, bucket, sorted, merge and fused over
neutral, banks, selected, columns. Report full pools and held-out pairs.
Development selection uses seed 37, screening seed 47, confirmation 211/223,
reserve 311/313/317. Reserve mixture is the equal-weight geometric mean
of class times 0–3. Two changed generators are secondary, never shown
to live participants. Use the fastest conventional O3 seed by confirmation
mixture as the external reference, fixed separately per task. Primary
screening loss uses each matched cohort's own best. Include a cheap single
sample and longer three-sample timing per build after warm-up.

Run agent refinement on all ten primary seeds with the family descriptions
in common.py. Include one repetition per task (sorted, fused). Local permits
changes within the same index, traversal and materialisation. Hash layout,
width and reservation are local. A new traversal, dispatch between strategies,
replacement of the index or switching between always and conditional scatter
is structural. Record ambiguous classifications and adjudicate sources before
reserve. Parameter-only automation gets the same 80 s ceiling as agents.
Aggregate the four public class times geometrically when selecting. Keep
nominations by class as secondary screening diagnostics.

Use three independent discovery sessions per task, 90 s including builds,
one implementation per declared family plus starter, up to five, in order
of first success. Require a label, inspect the source before revealing reserve,
and retain diversity shortfalls. Freeze the best public O3 nomination, then
fork into a local and an open agent (80 s each, same automated tools) and
unscreened automation. Reuse the same frozen portfolio for H, screen all
with O1 and refine two by the fixed generator. Replay O0 and O3, random
(seed 2600 + block) and structurally stratified screening. Use no reserve
feedback and charge actual builds to each policy. D refines the starter,
C delivers it, A and X have 170 s each with the same starter. X chooses its
own allocation with access to the same automation and must explain choices.
All eligible deliveries use O3. Same public seed 101 + block. Checkpoints
at 45, 90, 130, 170 s for full runs and 40/80 for the matched refinement.
Each fork pays the whole discovery allowance before new actions. Issue
a single standing nomination at each deadline, lowest public O3 time seen
so far among eligible attempts including the starter. Hidden failures fail
that delivery. Report distinct source and native counts and cold/marginal
costs. Pilot setup includes common work 11:50:24–11:52:59 UTC, generator,
seed and pilot work 11:52:59–11:55:18 including waits. Seed sessions overlap
these windows. No active investigator token attribution.

## Measurement details before delivery scoring

The class mixture uses total request time. Primary ranks and nominations
use one scalar geometric mean of 0–3 per build. Per-class diagnostics
re-rank the same nominations without access to reserve. Changed cases are
a tiny sparse table and a repeated hot key range with many duplicate rows,
and an almost empty report and short two-group report in scored.py. The
agent packet sees only the earlier pilot generators, never these variants.
Do not deploy per-class dispatch using an oracle class label.

Keep K sweeps and automated inline trials in generation order. For live
discovery inspect the recorded algorithms by filename and source, merging
renames and local changes. The common seed counts towards the five. Fork
agents see at most one success per distinct strategy and the recorded O3
scores. Supply a common measured starter if discovery skipped testing it.
Prefer the original representative when a family is repeated. Assign
hybrids selecting between algorithms a distinct family and keep fixed
size-threshold tweaks within that family. Compact or alternative storage
of the same information with otherwise identical traversal is ambiguous.
Report sensitivity of flagged cases. Agents and automated sources are checked
at the same external boundary. A build that cannot run in 30 s is recorded
as a failure. Check attempts against contract and tests, no formal assurance.

For each nominated source run a fresh release build, independent edge cases,
memory probe, and five shuffled independent seeds with warmup and seven
rounds. Retain all eligibility failures. Confirmation seeds only choose
references. Use reserve seed medians for the reported winner comparisons.
Use deterministic hash of source to order jobs within a frozen block,
assign processes across 0–3, repeat the important decisions in paired
single-core runs. Keep diagnostic extra placements separate from the score.
Input setup, scalar oracle and destructive equality checks are outside the
clock. Reclaiming the returned result is timed. Each measured repetition
is followed by a separate, fully checked request on the same input.

### Portfolio decisions at discovery close

See portfolio.py for the fixed mapping of successful submissions. Offset
lookup follows a second dependency to the original rows. A packed payload
alone leaves chains+dense unchanged, so lookup 1 and 3 each lose one
proposed representative. The history cache, probing and chaining use
different collision algorithms. Run detection, block testing, hot-key
accumulators, and a dispatcher between them are distinct. For the
stratified two, take the first direct-index or unconditional-scatter
submission and the first remaining strategy with a different traversal or
index (the starter). For automated continuations charge one complete
observed compile, link, edge and timing sequence per new configuration,
reuse the existing O3 portfolio evidence, and debit the entire cheap
screen including the two extra diagnostic classes. No timing from classes
4 or 5 enters selection. Charge an identical starter build at the front of
all full campaign accounts, including live nominations. Report the hard
cutoff sensitivity if a final attempt crosses it. Automated selection uses
Python arithmetic over existing records, report this overhead separately.

The original public driver differs from the offline driver in the two
shifted distributions. Debit both O3 builds when screening a live source
with the latter, even for the same candidate object. Only the supplied
offline starter avoids a second O3 build. For the matched automated route
the O3 screen and delivery share the same offline binary. For matched live
sessions use their clock as recorded, with a common supplied starting score
as a separate fallback. Archive unselected matched generator points for
descriptive saturation only. The supplementary stress probe includes
million-row cases, late outliers and collision-heavy histories. These tests
sample the heap obligation. They cannot certify the maximum over all valid
combinations of batch counts, totals and skew.

### Additional reuse diagnostic after inspecting unrestricted source

Two unrestricted agents moved the small chain construction into each
query. Before opening reserve data add a separate diagnostic, outside
the score. Re-run final lookup nominees on class 0 with 128 batches
instead of one. Keep 512 rows and 64 queries per batch. Compare
fingerprints with the scored binaries. Never feed these results back.
