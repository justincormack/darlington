# Experiment 03 — Property-driven static selection

[Results and reproduction](experiments/03-static-selection/report.md)

## Aim

Can a producer or caller establish enough information to select a single implementation before execution? Measure the cost of obtaining that information, prove the choice valid, and check whether the complete pipeline benefits. A successful static choice can be the reference.

[Experiment 02](experiments/02-property-driven-updates/report.md) gives us a specific unresolved question. Its [policy helper](experiments/02-property-driven-updates/edits.py) accepted a proof and returned a mode number. The [caller](experiments/02-property-driven-updates/Sparse/Caller.lean) passed that number to a dispatcher. The proof justified a decision, but the experiment did not establish whether the compiled caller eliminated the decision machinery. On shared inputs with 2,048 writes to 32,768 elements, validation and update together took twice as long as the snapshot alone.

## 1. Establish what disappears

Use the [existing kernels](experiments/02-property-driven-updates/Sparse/Core.lean), [theorem](experiments/02-property-driven-updates/Sparse/Proof.lean) and stride-16 producer. Keep the same list representation, input preparation, caller obligations and output consumption across these paths.

| Path | Decision and purpose |
| --- | --- |
| Unconditional snapshot | Always read the original. Establish the cost of doing no selection. |
| Direct current | Call the current-value kernel on a known-valid schedule. Establish the cost of the desired call path. |
| Proved static choice | Require `Valid xs.size indices` in the Lean interface, prove the wrapper agrees with the snapshot and call the chosen kernel directly. Compare with direct current. |
| Previous mode-based choice | Pass the constant choice through the previous dispatcher. Check what the compiler removes on its own. |
| Runtime validation | Run the existing validator and fallback. Include all scans, workspace and dispatch in the timing. |

Keep public error handling equal. For the main comparison all schedules are in bounds. With arbitrary external indices, reject invalid bounds consistently or charge every path for establishing them. Use repeated indices as a negative control. A direct call to current is ineligible there.

Build each production path separately. Keep the test harness from introducing its own per-call selector. Trace the caller through Lean IR, generated C and linked machine code. Check for a remaining validation scan, mode test, indirect call or extra traversal. Distinguish these from array bounds checks and storage reuse checks inside the chosen implementation. Report separately whether the unused variant was elaborated, compiled, linked or reachable. An erased proof alone establishes none of those facts.

## 2. Change where the property comes from

Start with one producer change and one caller change. Compare each independently before combining them.

- **Producer.** Replace a materialised index list with a range described by a start, count and positive stride. Prove bounds and distinctness from the construction. Use the same range representation for both update implementations. Connect the actual range loop to the list theorem by proving equality of the visited indices or of the resulting arrays. Report any gap. Measure construction and traversal separately to identify savings from avoiding the list.
- **Caller.** Move the last read of the original before the update when only its summary is needed. Keep the case where both arrays must be returned. Verify lifetime and copy behaviour in untimed probes. The distinctness proof survives either caller, while the best static choice may change.
- **Limit of the rewrite.** Supply a schedule that revisits an index. Keep the snapshot for a producer known to repeat. For unknown schedules compare the unconditional snapshot with runtime validation. Do not silently sort, deduplicate or change the accepted input domain to obtain a proof.

Try a second producer, such as concatenated disjoint ranges, if it tests whether a small lemma can be reused. Avoid a general selection library.

## 3. Price the proof and judge the decision

For the same runtime body compare a direct call, a call with a local proof and a call reusing a separately compiled lemma. Start with simple facts such as positive stride, an upper bound and distinctness. Separate time spent discovering a proof from checking it. Record source size, dependencies, failed attempts, cached and clean build times and manual repair. Use matched edits to a stride, a range boundary and a caller obligation. Show where an invalid producer fails to typecheck or requires switching back to the reference.

Before timing, write down a static choice per producer and caller using only facts available at that point. Use the previous model to identify likely costs, including copies, overwritten values and validation. Keep the rule small. Do not introduce a runtime predictor to improve the score.

- Reuse sparse and dense controls from Experiment 02. Reserve a new density and a new producer or caller combination for evaluation. If one binary must cover several input regimes, fix the workload mix first and make one choice for that binary.
- Measure complete pipelines, including schedule creation, summaries, checks, output consumption and destruction. Retain isolated kernel timings to explain differences. Use the [paired sampling method](experiments/02-property-driven-updates/NOTES.md) and ordinary cached Lake builds.
- Report time saved against the unconditional reference and excess time over the fastest eligible choice available with the same information. A per-input best result is an additional diagnostic upper bound on savings. Report prediction error separately. Retain ties, regressions and cases where validation cannot pay for itself.

## Deliverable

For each piece commit the aim, prediction, sources, proofs, reproduction commands, observations and conclusion. Update the [working contract](experiments/02-property-driven-updates/current_value_update.yaml) only where evidence changes. Finish with a short table of producer facts, chosen implementations, remaining runtime work, proof maintenance cost and measured pipeline effects. Carry a representative sparse and dense case into [Experiment 04](experiment-04-efficient-primitives.md).
