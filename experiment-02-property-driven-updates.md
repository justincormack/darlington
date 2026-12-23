# Experiment 02 — When can a sparse update discard the snapshot?

## Aim

Can a reusable Lean theorem justify an optimisation that depends on the pattern of writes? Measure how much work is needed to preserve the theorem and the runtime gain when the update pattern changes.

[Experiment 01](experiments/01-source-to-c/report.md) found that reading the evolving array avoided one copy with unique ownership. With a shared input both versions copied. Testing established agreement for a fixed stride. This experiment separates the condition for **correctness** from the condition for **profitability**.

## First piece — establish the boundary

Start with the [two measured kernels](Benchmarks/Update/). Generalise the schedule to a list of in-bounds indices. In the reference, write the increment of the original value to each scheduled index. In the derived version, increment the current value at each index. Keep UInt64 wraparound and compare the entire returned array.

- Exhibit a failing case first. On input `#[0]` with schedule `[0, 0]`, the snapshot gives `#[1]` and the current-value version gives `#[2]`.
- Prove that distinct indices suffice. A useful invariant says that every index still to be visited has its original value. Prove size preservation and equality of results, then discharge distinctness and bounds for stride 16.
- Relate the theorem to the actual timed Lean functions. Record any remaining gap if the proof uses a simpler model. Keep semantic proofs separate from evidence about native memory reuse.

Retain the counterexample as a regression test. If a schedule lacks evidence of distinctness, select the reference. Unique ownership alone cannot justify the rewrite.

## Second piece — measure the cost of using the property

Compare a statically known stride with schedules supplied at runtime. Measure reference, statically justified derived code and a checked path that falls back on repeated indices. Time the check separately and include it in the end-to-end decision. Give the reference the same input representation. Avoid materialising a list of indices solely for one side of a fixed-stride comparison.

Repeat both ownership regimes, keep the untimed copy probe, and report result disposal separately. Include short and long arrays, sparse and dense writes, and early and late duplicates. Start with the previous sizes and O1/O3 for exploration. Expand the matrix before making claims about the cheapest qualifying build.

## Third piece — change the source

First establish the ordinary Lake baseline with stable dependencies in separately compiled modules. Compare a no-change build, a change of stride and a change that introduces repeated writes. Record which modules and proofs rebuild, wall and CPU time, how often checks recur, and any manual repair. Include a whole-module build for context. Preserve the previous cached build between edits.

For each piece commit the source, evidence and conclusions separately. Report whether the property made a rewrite safe, whether it improved the measured workload after selection costs, and whether subsequent edits reused or invalidated the reasoning. Use those results to decide whether to investigate build-time selection or spend more effort deriving properties.
