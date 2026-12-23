# Predictions before timing

## Kernels

Use both O1 and O3. The first five paired rounds screen cases and the next nine estimate effects. Use the second and eighth ordered ratios of nine as an exploratory median interval. Call the contrast material if the interval is wholly outside 0.95–1.05, negligible for that contrast if wholly inside, otherwise unresolved. Report the exact comparison. These cutoffs describe this machine and do not establish equivalence elsewhere.

Train one model per implementation and level on random values and evenly spaced schedules at lengths 256, 4096 and 32768. Include no writes, one, n/16, n/4 and n writes. Predict new lengths 1024 and 8192, three densities at each, and the alternate orders and values at 4096 and 32768. Target median absolute relative error below 15% per implementation and at least 90% of choices within 5% of the fastest eligible direct kernel. Report results even on failure. Hold the fixed-stride comparison and duplicates out of training. Predict checked execution by adding independent validation times to the predicted selected path.

Expect zero copies at zero writes, otherwise one copy for the reference and for shared current, zero for unique current. Expect one full release inside the call only for a copying unique reference. Lean emitted extra schedule-list increments and decrements in current, so dense schedules may erode the advantage. Validation uses lean_mk_array then lean_byte_array_mk. Expect size-dependent setup even with early duplicates. Test the other factors as hypothesised in the plan.

## Caller

Use the two fitted models unchanged. On stride 16, n=32768 at O3, current should drop from 24.53 µs to 9.78 µs if the summary moves first. Snapshot should rise from 23.61 to 43.31 µs because it releases the old array. Predict the same absolute deltas for total pipeline time as a first approximation. Checked should follow current if validation stays fixed. Predict unchanged copy counts when returning both arrays. Check whether total times move less than 5% despite kernel gains. Add a dense schedule as a stress case.

## Last-reference follow-up

Refit only current on the original training observations with one additional coefficient for writes replacing a last reference. Predict this count as w for unique, zero for shared, limited to arrays with separately boxed elements and distinct writes. Expect a positive coefficient and a reversal for dense ownership changes. Before the new run, fix lengths 2048, 16384 and 65536 and densities 1/8, 1/2 and 1. Retain the term for time estimates only if median absolute relative error falls on the 18 new cases per level at both levels. Check 32768 at stride 8 separately for the edit study. Keep the original comparison for decision accuracy.

## Source changes

Start each trial from the same cached stride-16 caller. Compare nine paired Lake builds per edit, shuffling layout and edit order. No-change should reuse all artefacts. Expect the general proof and core to survive each edit in the split layout. A stride-8 schedule needs a new arithmetic lemma. A duplicate schedule should refute the old obligation and force fallback. Returning both arrays should preserve the proof and remove the reuse benefit. Time automatic validation separately from human or agent authoring. Use the previous revised current model to predict 24.09 µs for 32768 unique elements at stride 8.

The [first edit series](data/edits-pilot.csv) emitted a Lean linter warning for an unused List.range' simplification hint in the negative example. Removed the hint and repeated all nine rounds for both layouts and all revisions before interpreting build costs. The runner regenerates the final series only.
