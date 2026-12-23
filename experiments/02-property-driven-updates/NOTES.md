# Predictions before timing

## Kernels

Use both O1 and O3. The first five paired rounds screen cases and the next nine estimate effects. Use the second and eighth ordered ratios of nine as an exploratory median interval. Call the contrast material if the interval is wholly outside 0.95–1.05, negligible for that contrast if wholly inside, otherwise unresolved. Report the exact comparison. These cutoffs describe this machine and do not establish equivalence elsewhere.

Train one model per implementation and level on random values and evenly spaced schedules at lengths 256, 4096 and 32768. Include no writes, one, n/16, n/4 and n writes. Predict new lengths 1024 and 8192, three densities at each, and the alternate orders and values at 4096 and 32768. Target median absolute relative error below 15% per implementation and at least 90% of choices within 5% of the fastest eligible direct kernel. Report results even on failure. Hold the fixed-stride comparison and duplicates out of training. Predict checked execution by adding independent validation times to the predicted selected path.

Expect zero copies at zero writes, otherwise one copy for the reference and for shared current, zero for unique current. Expect one full release inside the call only for a copying unique reference. Lean emitted extra schedule-list increments and decrements in current, so dense schedules may erode the advantage. Validation uses lean_mk_array then lean_byte_array_mk. Expect size-dependent setup even with early duplicates. Test the other factors as hypothesised in the plan.
