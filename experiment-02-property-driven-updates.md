# Experiment 02 — When can a sparse update discard the snapshot?

[Results and reproduction commands](experiments/02-property-driven-updates/report.md)

## Aim

Can the requirements of a faster implementation guide changes to its callers? Establish when a sparse update is correct, predict when it saves work, and measure whether a caller can establish the useful conditions cheaply.

[Experiment 01](experiments/01-source-to-c/report.md) found that the current-value update avoided a copy on uniquely owned inputs. At 32,768 elements and O3, it took 11.6 µs against 44.5 µs for the reference. With shared inputs both took about 24 µs. The stride was always 16, so increasing array size also increased the number of writes. Those measurements cannot separate the cost of copying from the cost of writing.

Keep the [implementation contract](experiments/02-property-driven-updates/current_value_update.yaml) beside the evidence. It starts with the measured kernels and the limits of the existing results. Update it in each piece. Use this one record to discover what helps a caller choose an implementation and what is costly to maintain. Leave general schema design for later.

## 1. Establish the correctness boundary

Start with the [two measured kernels](Benchmarks/Update/). Generalise the schedule to a list of in-bounds indices. The reference reads every old value from the original snapshot. The derived implementation reads from the evolving result. Both increment with UInt64 wraparound. Compare the entire returned array.

- Exhibit a failing case first. On input `#[0]` with schedule `[0, 0]`, the snapshot gives `#[1]` and the current-value version gives `#[2]`. Keep this as a regression test.
- Prove that distinct indices suffice. A useful invariant says that every index still to be visited has its original value. Prove size preservation and equality of results, then discharge distinctness and bounds for stride 16.
- Connect the theorem to the actual timed functions. Record any gap between a proof about a model and the implementation. Check empty schedules, boundary indices and wraparound.

Use the derived implementation only with evidence of bounds and distinctness. For in-bounds schedules with repeated or unknown indices, fall back to the snapshot unless a runtime check establishes distinctness. Handle out-of-bounds inputs consistently before either implementation. Uniqueness of the input storage affects cost. It cannot justify the rewrite.

## 2. Construct and test a performance model

Start with a prediction in time per call for each implementation. Let `n` be array length and `w` the number of scheduled writes.

```text
update time ≈ fixed cost + cost per write × w
            + cost per copied element × n × copies
            + cost per released element × n × full array releases
checked time ≈ validation and selection time + selected update time
```

Predict copies from ownership and implementation before timing. For nonempty distinct schedules, start with one copy for the snapshot and one for the current-value update only if shared. Predict zero copies for no writes. Count only releases inside the measured region. Check these predictions with separate untimed probes at entry and at the writes. If copying and release always coincide in a comparison, report the combined cost until a control separates them.

Use a small set of paired contrasts. Keep other inputs fixed within each contrast. Start with lengths 256, 4096 and 32768, reusing the [first experiment's sampling method](experiments/01-source-to-c/method.md).

| Factor | Hypothesis | Comparison |
| --- | --- | --- |
| Ownership | Unique storage permits reuse | Keep or release an alias of the same input before the call |
| Array size | Copying depends on length | Vary length at a fixed count of writes, including a single write |
| Number of writes | Ordinary update work grows with count | At fixed length vary the count from zero through sparse to dense |
| Duplicate indices | Repetition changes eligibility and check cost | Hold schedule length fixed and compare all-distinct indices with an early or late repeat |
| Distribution of writes | Locality may affect access cost | Cluster or spread the same number of writes, then shuffle the same index set |
| Element values | Values should have little effect | Compare zero, seeded random and near-overflow values with the same storage representation |
| Exact stride | Density and locality may explain most of its effect | Traverse the same index set in different orders using strides coprime to its size, wrapping at the end. Record any remaining differences in locality |

Compare static schedules, dynamically supplied schedules already known to be valid, and a checked path with fallback. Use the same schedule representation on both sides of a comparison. Avoid materialising indices for just one side. Time validation separately and include it in the complete checked path. Measure any allocation or workspace needed by the check. Start with O1 and O3 and expand the matrix before claiming a cheapest qualifying build.

Fit the simple model on a subset and predict held-out sizes and schedules. Record the split, error tolerance and smallest effect worth acting on before the follow-up run. Compare predicted and measured time and whether the model chose the cheaper eligible implementation. Add factors only when they improve predictions on fresh cases. For each factor report **material**, **negligible within the tested range**, or **unresolved**, with the regime and uncertainty. Call an effect negligible only when the interval fits inside the chosen tolerance. Retain correctness checks even when their timing impact is negligible.

## 3. Establish the useful property in the caller

Build a small pipeline that prepares an array, updates it and consumes the results. Hold the update function fixed while changing the lifetime of the caller's reference. Run each caller with both eligible implementations.

| Caller | Behaviour | Expected outcome |
| --- | --- | --- |
| Unnecessary retention | Produce a summary of the original input after calling the update, keeping the original live across it | Expect a copy for a nonempty update |
| Earlier release | Compute the same summary before the update and retain just the scalar | Expect reuse when no other aliases remain |
| Required snapshot | Return both the original and updated arrays to a downstream consumer that needs both | Both implementations must preserve the original |

The first two callers must produce identical summaries and updated arrays. The third has a different obligation. Compare implementations within that caller and verify that both returned arrays have the required contents. Inspect generated code and probe sharing to establish whether Lean already shortened a lifetime. If it did, report that result.

Predict the effect of changing the caller using the model from piece 2. Time the update alone and the entire pipeline, including preparation, summary work, checks, consumption and disposal. Count copies across the pipeline and identify where they occur. Record peak live storage where measurable. Moving a scan can also change cache warmth. Use the snapshot implementation as a control for the change in order. Report cases where the kernel improves while the complete pipeline stays flat or gets slower.

## 4. Change the source and maintain the contract

Establish the ordinary Lake baseline with stable dependencies in separately compiled modules. Preserve the cache across edits. Include a whole-module build for context. Compare a no-change build with the following changes, one at a time.

- Change the stride. Check whether the proof still applies and the performance prediction remains accurate.
- Introduce repeated writes. Check that the previous justification fails and selection falls back safely.
- Change the caller to require the original snapshot. Check whether the theorem remains valid while the expected benefit changes.

For each revision record which modules and proofs rebuild, wall and CPU time, recurring checks and manual repairs. Update the contract with the precise scope of any theorem, benchmark and copy evidence. Identify which facts survived, which became stale and which the caller actually used. Keep earlier evidence traceable through Git.

Commit each standalone piece with its aims, predictions, source, reproduction commands, results and conclusions. Use the findings to decide whether the next priority is deriving properties upstream, selecting implementations or improving the model.
