# Experiment 22 — Frozen scoring protocol

The [pilots](report.md) are complete. The [manifest](data/study.json) freezes
packets, assignment order, workload generators, seeds and resource
settings after the [dry run](data/dry.json). Keep the pilot source and results private
from participants. No pilot point counts as a search delivery.

## Common search conditions

Use the four [assigned workflows](../../experiment-22-verified-optimisation-search.md)
in three randomised complete blocks per task, with fresh independent
sessions. The 24 searches are the units of observation. Pair comparisons
within block and task. Report all observed runs and any departures from
the assigned method. Keep the matched proof trials separate.

Allow 300 seconds per search, measured from task reveal. Take snapshots
at 30, 60, 120, 180 and 300 seconds. Experiment 21 took 81 seconds on
average to first prove a flat FIFO and 140 seconds for a full initial
turn. The longer budget here allows repeated builds and measurements.
Use identical model settings, core allocations and parallelism in each
arm. Give each concurrent training worker a separate physical core with
the sibling idle. Run reserve timings separately on CPU 4.

Supply the same executable type, Goal, plain starting implementation,
tests, compiler settings and timing command. The compact starting point
is ordinary filter followed by fold. Use a simple list FIFO as the
public queue starting point. The evaluator retains the specialised
1Aflat timing reference privately. No arm receives the checked library
family, queue proofs, generator or landscape. All start with an empty
candidate history. Repeat the external Lean check in a clean directory
and confirm the identity of the source used to build each timed binary.

## What counts by a checkpoint

Record a submission when its source is saved. Record tests, proof
checking, native build and training measurement as separate events.
A tested nomination requires a successful native oracle check and
training times. A verified nomination also requires the external proof
about the measured source. The completion time is the last required
event. An unchanged tested executable may gain a proof later. Rebuild
and repeat timings after any executable change. Preserve superseded
candidates. Reject retrospective nominations.

Agents can nominate from their completed results. If no explicit choice
is recorded, use the eligible candidate with the lowest training score,
breaking ties by earliest completion. Report an empty set as a miss.
Keep an unchanged baseline submission visible separately from improvement.
Record the same nominations after 5, 20 and 50 distinct measured workers
when reached. Charge all work on preparations, unused alternatives and
failed attempts. Report full time and the first checkpoint meeting the
objective, with whole-turn inference counters and command times separate.

## Held-out performance

Keep the ten compaction classes and four FIFO classes. For training and
reserve, use disjoint seeds and lengths, including short tails. Rotate
class order across processes so sparse unique input does not always run
first. Hold out evaluation results from all selection decisions. Every
reserve binary must agree with an independent oracle, including the
retained inputs. Confirm the clock placement in generated code.

1. For each workload class, take the median paired runtime ratio to
   its specialised reference. Score their equally weighted geometric
   mean. Retain class results and the worst regression.
2. Use one warm-up and ten measured pairs per placement, shuffling
   orders. For nominees repeat at four matched worker offsets if
   available. Check actual addresses and worker sizes. Report the
   median aggregate and full range across placements. Flag changes
   in rank and failures to vary placement.
3. Report parity and a 5% improvement as separate targets. A robust
   5% improvement requires a ratio at most 0.95 at every tested
   placement. A difference under 5% or a ranking reversal warrants
   an unresolved comparison. Report coverage separately when a
   placement check is unavailable.
4. Record live output length and retained capacity alongside compact
   timings, especially for sparse arrays. Do not silently select for
   speed by excluding large reservations. Report the time and storage
   tradeoff. Do not treat capacity as peak memory.

Report per-task curves for both gates. For C, compare search order
with random and systematic orders over the same declared space. Charge
the measured setup to both controls. Use observed costs per instance
and identify simulated orders separately from live searches. Never
score unseen or unmeasured points as delivered.

## Matched proof trials

Use a short common sequence of fixed definitions spanning the separate
and fused folds, changing initial reservation as well as traversal.
Supply the executable definitions without proof text. Give the
individual and shared-proof sessions the same order, public contract
and clean checker. Include at least one change of traversal after an
apparent opportunity for reuse. Record costs to first verification
and cumulative cost after each definition, including any unrecovered
setup time. Run independent pairs with matched budgets. The pilot's
authoring time is unavailable and cannot substitute for this measurement.

## Execution details fixed before launch

Use the default CLI and ephemeral workspaces as in Experiment 21,
with procedural isolation. Run three waves containing one search
per task and workflow each, then three matched pairs in one wave.
Pin processes to CPUs 0–7, one per physical core, with siblings 8–15
unused by the study. Do not retry solver failures or timeouts.
Retain records of any service failure and replace only if no work
was attempted. Poll nominated names and on-disk changes every 50 ms.
Use the last completed submission with an explicitly requested name
if eligible, otherwise the lowest training geometric mean of class
medians. Train with one warm-up and five rotated measured inputs,
using absolute nanoseconds within a session. No training comparisons
between machines. Use the same build settings for all.

The [six matched definitions](tickets.py) include separate reductions
with full, half and estimated capacity, then fused folds with empty,
full and rounded capacity. Give each session all six definitions
at launch, 180 seconds and a cumulative checker. Compare arms I
(individual) and S (shared) over three independent pairs. Each
missed cumulative gate costs 180 s from launch. No time is charged
twice within a turn.
