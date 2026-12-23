# Experiment 05 — Maintaining an activity grid

[Results and reproduction](experiments/05-activity-grid/report.md)

## Aim

Can we keep a useful optimisation as an application changes its inputs and
reporting obligations? Build a small Lean service loop over an in-memory
stream of sensor reports. Each cell counts the number of intervals in which
its sensor was active. A retransmission within an interval counts once.
At each interval produce row totals and retain the updated grid for the next
interval. This gives both the producer and the consumer a reason to care
about the same storage.

## 1. Fix the observable behaviour

Use a flat boxed reference grid of UInt64 counters. Increment from the
interval's starting value, saturating at the maximum. Read repeated positions
from that same snapshot. Reject an out-of-bounds interval atomically, even
when a duplicate precedes the error. Row totals wrap modulo 2⁶⁴. Compare
every emitted total, acceptance decision and final cell against the reference.
Seed tests near overflow, with empty intervals, odd widths and updates at both
row boundaries.

Start with scheduled scans of disjoint rows and a single report per interval.
Prove the logical schedule valid by composing the range lemma with row
bounds and disjointness. Recheck equivalence for saturation. The previous
unit-increment theorem does not directly cover the changed value function.
Keep the reference available for external reports.

## 2. Decide at the producer

[Experiment 03](experiments/03-static-selection/report.md) found that removing
the list mattered more than choosing the kernel on dense scans. Start with a
range loop for both kernels. Compare early release and a consumer requiring
the previous grid. Predict the choice per caller before measuring. Keep one
decision per workload mix and score against the best eligible fixed choice.

[Experiment 04](experiments/04-efficient-primitives/report.md) found a sparse
conversion penalty and a benefit from repeated aligned reductions. Compare
boxed storage with directly produced packed words and with conversion from
a boxed checkpoint. Compare a checked tight row view with directly produced
padded rows. Include allocation, input decoding, updates, queries, checkpoint
retention and release. Establish alignment of the payload after each allocation
and prove the physical address calculation skips padding. Inspect the actual
reduction loop. Keep construction and reuse costs separate.

## 3. Introduce changes one at a time

1. Accept delayed and repeated sensor reports. Preserve the scheduled producer
   and test the unconditional snapshot against validation on external inputs.
2. Add overlapping rectangular queries between updates. Include one and eight
   queries, vary start columns and keep the observed mix fixed before selection.
   Measure actual row reuse. A slice can lose its parent's alignment.
3. Require an audit snapshot for selected intervals. Re-evaluate ownership,
   copy paths and the benefit of the packed layout.

Commit the baseline and each revision separately. Record failed assumptions,
proof repairs, cached builds, paired pipeline samples and excess time over the
best eligible decision. Keep a held-out mix of widths, density and query counts.
Use the existing compiler and small scripts. Only propose shared tooling for
problems that recur across revisions.
