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
