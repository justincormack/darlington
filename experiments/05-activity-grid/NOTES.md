# Experiment 05 decisions before timing

Give each case equal weight. Use eight rows, six intervals per stream.
Development cases cross widths 512 and 4095 with strides 1 and 16. Keep
(1023, 7, 3), (2048, 3, 5) and (3073, 11, 2) as held-out (width, stride,
query count) cases until after the audit revision. Use one and eight queries
in development once rectangles are added. Compare the same logical work
within a caller. Use five screening rounds then nine fresh shuffled rounds,
with three warmups per batch. Report paired median ratios with second and
eighth order statistics. Use a 5% practical margin as in Experiment 03.

Start with a direct padded packed producer. Six cycles of row consumption
should repay a small alignment adjustment, especially at odd widths.
Select current for early release and snapshot for required originals. Keep
one fixed choice per caller over the mix. Compare total mean costs over
cell medians against boxed snapshot and the fastest fixed eligible policy.
Treat conversion as a separate input contract. For an existing boxed
checkpoint predict packing will pay over six cycles.

Expect duplicate checks to be hard to repay on packed external reports.
Predict padding will help most for repeated full rows. If audit obligations
are sparse, expect current to keep most of its advantage on other intervals.
Before each revision record any updated choice and the evidence for it.

## Revision 1

Use the original two caller obligations. Give distinct and mixed external
streams equal weight. Each has two fragments per interval, with the second
fragments arriving in reverse interval order before this six-interval batch
closes. Mixed has two distinct, two repeated, one empty and one invalid
interval. Predict padded snapshot for both sources and callers. Even the
largest copy saving in the packed baseline leaves little time for validation.
Keep the tighter layout eligible given the small baseline gap.

## Revision 2

Cross the four development scans with one and eight rectangles per interval,
starting at column zero or one with equal probability. Compare a fixed choice
over all 16 cells. Rectangles span six consecutive rows and width minus one
columns. Their top row cycles through 0, 1 and 2. The scheduled producer
knows row boundaries, so keep padded current for early and padded snapshot
for required, including conversion. Expect a loop benefit at zero and a
loss at one. Check external inputs for correctness with the new consumers.

## Revision 3 and held-out decisions

Keep the pre-update grids for intervals 0 and 2 through all six intervals.
Read all their rows after processing, then release both. Compare with a
matched early caller in the same build. Use the same query matrix as
revision 2. Predict two copies on audit current and six on snapshot.
Choose tight current for scheduled inputs and tight snapshot for external
inputs, including when converted. This trades speculative alignment gains
for simpler ID processing and no padding. The decision stays fixed across
widths, densities, columns and query counts.

On the reserved tuples above use both starting columns. Score scheduled
and mixed external producers separately for both audit and early. Do not
tune on these results. Repeat the external development controls on the
final binary because revision 1 had no CPU contention log.
