# Experiment 07 decisions before measurement

Use the pinned 06 crate, ordinary safe Rust and the same bytes, query,
audit and error contracts. Keep the direct producer for timing. Also
check checkpoint semantics with the full oracle corpus. Each trial
includes grid creation, decoding, validation, all six intervals, summaries,
queries, audit consumption and destruction. The resident packet buffers
and hex transport are outside the clock for both implementations.

1. Compare idiomatic Owned with borrowing two typed fragments per interval.
   Expect savings proportional to the number of external IDs, less the
   cost of reading valid IDs twice. Compare at widths 512 and 4095,
   strides 1 and 16, distinct and mixed (zero queries) and scheduled
   controls (eight queries), left 0, all three callers. Also repeat the
   three fresh geometries from 06 on mixed traffic with left 1.
2. Test reuse of snapshot storage on repeated calls, accounting for
   creation and final disposal. Expect high sensitivity to allocation
   policy around large grids. Separate one stream from eight consecutive
   streams and include a control with glibc thresholds raised to 2 MiB.
   Preserve the full contents and read times of the mandatory originals.
3. Reserve **(width, stride, queries, left)** of (769, 19, 2, 1),
   (2305, 4, 6, 0) and (6143, 3, 1, 1) for a single final evaluation.
   Cross scheduled, distinct and mixed reports with early, required and
   audit callers, eight streams per batch, default allocator. Freeze
   concrete choices after development, before sampling these 27 cells.
   Report equal-cell mean time and regret against fixed alternatives.

Shuffle cases and variants in five preliminary rounds then nine estimation
rounds. Use paired median ratios with second and eighth order statistics.
Look for effects beyond 5% in the complete service, including sensitivity
to allocator and binary changes. Keep a simpler choice for marginal results.
No runtime classifier or density inference from packet contents.

## Frozen after 07.2, before sampling the reserved cases

For the default glibc, eight-stream caller, choose at concrete call sites.

| Known caller | Scheduled producer | External producer |
|---|---|---|
| Early | idiomatic | borrowed |
| Required | reused | reused |
| Audit | reused | reused |

Use the existing scheduled baseline where no snapshot is needed. Choose
borrowing for external reports without predicting density. For both
retaining callers the default eight-stream averages favour reuse for
both formats, accepting a known risk on large scheduled cases. Do not
infer a threshold from a single reversal. Compare with each of the
three fixed implementations on all 27 cells, including fixed reuse
which simply has no snapshots to store for Early. Use relative excess
of the equal-cell mean of medians over the best fixed mean as regret.
