# Predictions before timing

## Kernels

Use both O1 and O3. The first five paired rounds screen cases and the next nine estimate effects. Use the second and eighth ordered ratios of nine as an exploratory median interval. Call the contrast material if the interval is wholly outside 0.95–1.05, negligible for that contrast if wholly inside, otherwise unresolved. Report the exact comparison. These cutoffs describe this machine and do not establish equivalence elsewhere.

Train one model per implementation and level on random values and evenly spaced schedules at lengths 256, 4096 and 32768. Include no writes, one, n/16, n/4 and n writes. Predict new lengths 1024 and 8192, three densities at each, and the alternate orders and values at 4096 and 32768. Target median absolute relative error below 15% per implementation and at least 90% of choices within 5% of the fastest eligible direct kernel. Report results even on failure. Hold the fixed-stride comparison and duplicates out of training. Predict checked execution by adding independent validation times to the predicted selected path.

Expect zero copies at zero writes, otherwise one copy for the reference and for shared current, zero for unique current. Expect one full release inside the call only for a copying unique reference. Lean emitted extra schedule-list increments and decrements in current, so dense schedules may erode the advantage. Validation uses lean_mk_array then lean_byte_array_mk. Expect size-dependent setup even with early duplicates. Test the other factors as hypothesised in the plan.

## Caller

Use the two fitted models unchanged. On stride 16, n=32768 at O3, current should drop from 24.53 µs to 9.78 µs if the summary moves first. Snapshot should rise from 23.61 to 43.31 µs because it releases the old array. Predict the same absolute deltas for total pipeline time as a first approximation. Checked should follow current if validation stays fixed. Predict unchanged copy counts when returning both arrays. Check whether total times move less than 5% despite kernel gains. Add a dense schedule as a stress case.

## Last-reference follow-up

Refit only current on the original training observations with one additional coefficient for writes replacing a last reference. Predict this count as w for unique, zero for shared, limited to arrays with separately boxed elements and distinct writes. Expect a positive coefficient and a reversal for dense ownership changes. Before the new run, fix lengths 2048, 16384 and 65536 and densities 1/8, 1/2 and 1. Retain the term for time estimates only if median absolute relative error falls on the 18 new cases per level at both levels. Check 32768 at stride 8 separately for the edit study. Keep the original comparison for decision accuracy.
