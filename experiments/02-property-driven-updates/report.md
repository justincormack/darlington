# Experiment 02 — Sparse updates

[Plan](../../experiment-02-property-driven-updates.md) · [Working contract](current_value_update.yaml)

**The caller can establish a useful condition for reuse.** When it only needed a summary of the original array, computing that summary first removed a copy. With 2048 updates to 32768 elements at O3 the update went from 26.79 to 13.01 µs and the complete pipeline from 447.13 to 412.56 µs. A caller that actually needed both arrays still paid for the copy.

The two conditions have different lifetimes. Distinct in-bounds indices justify the rewrite, regardless of sharing. Unique ownership helps predict reuse, but dense writes can move element destruction inside the timed call. A model that better predicted elapsed time made worse implementation choices. Separately compiled proof and kernel modules stayed cached through all three source edits.

**Reproduce from the repository root.** Use Linux, the pinned Lean 4.37.1 via Elan, GNU binutils, Python 3 and NumPy (tested with 2.2.4). The first command builds the proofs and native tests, checks retained batch digests and regenerates the analysis tables. The second runs new measurements and replaces the recorded series in this checkout. Run it in a separate worktree to preserve local data. The earlier edit pilot is retained for context.

```sh
./experiments/02-property-driven-updates/reproduce
./experiments/02-property-driven-updates/reproduce --measure
```

## 1. Correctness boundary

**Aim and prediction.** Test whether the remaining reads still see the original values. A repeated write should invalidate that argument even if the array has a single owner.

**Result.** On `#[0]` with indices `[0, 0]`, the snapshot returned `#[1]`, the raw current-value code returned `#[2]` and the checked selector returned `some #[1]`. [Native tests](Check.lean) passed for 330 schedules at lengths 0–32 plus explicit duplicate and UInt64 wraparound regressions. The selector rejects out-of-bounds indices before choosing an implementation, including invalid suffixes after duplicates.

[Lean checked](Sparse/Proof.lean) size preservation for both functions and equality on every distinct in-bounds schedule. At each write, distinctness excludes the written index from the remaining schedule, preserving the remaining reads. A separate lemma establishes validity for stride 16 at every array length. The proof imports the [actual kernels](Sparse/Core.lean). The fixed case uses a precomputed list for both variants. The theorem does not cover the previous range-loop implementation, the Boolean validator, generated code or storage reuse.

**Conclusion.** A producer can justify using the current-value kernel without a runtime scan. Where no such guarantee exists, check bounds and distinctness or use the snapshot on known in-bounds schedules. Test the cost of that decision next.

**Reproduce.** Run all commands in this report from `experiments/02-property-driven-updates` with the repository's pinned Lean toolchain.

```sh
lake build
.lake/build/bin/check
```

## 2. Performance model and validation cost

**Aim.** Separate length, write count, ownership and input distribution. Predict both elapsed time and the choice between eligible kernels. The [notebook](NOTES.md) records the thresholds and split before timing.

**Method.** [The driver](bench.py) builds the pinned Lake harness and recompiles only Core.c at O1 and O3 with LTO disabled. [Build details](data/measure-build.txt) include hardware, commands and C hash. On logical CPU 4, run one persistent process per level, shuffled paired batches (seed 4711), three warmups per batch and 14 rounds. Retain the last nine for estimates. Inputs are fresh arrays. The same list is retained across calls. Exclude preparation, input parsing, digest and output disposal. Include the call, schedule reference management and any release inside it. The separate validation timer includes workspace creation and disposal. Both direct paths trust an upstream bounds guarantee. The checked path also enforces bounds.

[Raw O1](data/O1.csv) · [Raw O3](data/O3.csv) · [Untimed probes](data/probes.csv) · [Medians, IQR and predictions](data/model.csv) · [Paired intervals](data/contrasts.csv) · [Decisions](data/choices.csv)

At both levels there were 272 configurations per round. Python independently recomputed every batch digest, including the retained original. Diagnostic builds also checked all four invocations per configuration. The entry, nonexclusive set and last-reference release events matched the predictions. The classifier allocates an n-slot array before conversion to an n-byte buffer for every nonempty in-bounds schedule. Measured capacities at n = 32768 imply 256 KiB of pointer slots and 32 KiB of byte payload, excluding headers. These are allocation sizes, not measured peak RSS.

**Model.** Fit relative least squares to the training medians. Costs in ns are the intercept plus a term per write, per element copied and per element fully released. No release coefficient is identifiable for current because it never drops a full old array inside the call. These are empirical slopes, not timings of individual instructions.

| Level | Kernel | Fixed | Write | Copy | Release | Held-out median absolute relative error |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| O1 | Snapshot | 21.17 | 3.96 | 0.480 | 0.582 | 7.1% |
| O1 | Current | 20.08 | 5.09 | 0.435 | — | 19.5% |
| O3 | Snapshot | 20.69 | 3.83 | 0.481 | 0.601 | 6.0% |
| O3 | Current | 19.67 | 4.76 | 0.450 | — | 16.2% |

The 15% error target failed for current. For checked execution, adding the separately measured validation time to the predicted selected kernel gave errors of 11.2% and 10.6%. This requires a measurement of validation for that workload. At O1 the model selected a direct kernel within 5% of the best in 36/36 held-out cases, at O3 in 35/36. The miss was a shared zero-filled array at length 32768 (6% penalty). These are choices between two already valid implementations, excluding the cost of obtaining evidence. The fixed-stride comparison and duplicate cases are separate controls.

**Representative O3 medians in µs.** Each dynamic schedule below selects 2048 of 32768 elements.

| Schedule | Ownership | Snapshot | Current | Validation alone | Checked including fallback |
| --- | --- | ---: | ---: | ---: | ---: |
| Distinct | Unique | 46.87 | 13.72 | 25.78 | 40.89 |
| Distinct | Shared | 27.94 | 27.70 | 25.78 | 55.45 |
| Early repeat | Unique | 49.87 | ineligible | 20.80 | 72.44 |
| Late repeat | Unique | 48.76 | ineligible | 25.91 | 77.73 |

The proved stride-16 producer gave 13.72 µs on unique current at that size. Its list was prepared outside timing, just like the supplied schedule. The checked path on shared distinct input cost 2.03× the snapshot [1.90, 2.19]. With unique input the same ratio was 0.85 [0.76, 0.90]. On unique dense updates checked time reached 290 µs against 202 µs for the snapshot. The generated current loop increments and decrements schedule nodes where the snapshot worker borrows them, a possible contributor to the higher fitted write cost.

**Factor decisions.** Ratios below use paired O3 batches. Intervals are the second and eighth ordered values of nine, about 96% marginal coverage under independent continuous sampling. They are exploratory across many comparisons. See the contrasts table for both levels and unresolved cases.

| Factor | Regime and evidence | Decision |
| --- | --- | --- |
| Ownership | Current, 32768/2048, unique/shared 0.49 [0.48, 0.61] | Material |
| Length | Shared current, one write, 32768/256 elements 115× [114, 121] | Material |
| Writes | Unique current, length 32768, dense versus 1/16 density 13.8× [10.2, 14.4] | Material |
| Duplicates | Validator, 32768/2048, early repeat 0.81 [0.79, 0.81], late 1.00 [0.99, 1.01] versus distinct | Early material, late negligible for validation. Both invalidate direct selection |
| Distribution | Unique current, 4096/256, shuffled/spread 1.01 [0.98, 1.03]. At 32768/2048 interval [0.92, 1.28] | Negligible at the smaller size, unresolved at the larger |
| Values | Unique current, 4096/256, zero/random 1.00 [0.98, 1.03], max/random [0.97, 1.06] | Zero negligible here, overflow case unresolved |
| Exact stride | Permute the same 256 positions at length 4096 by steps 3 and 17. Both unique current intervals inside ±5% | Negligible here, unresolved at length 32768 |

**Conclusion.** The simple model is useful for choosing between known-valid alternatives on this sample. It is less reliable for predicting absolute times. Prefer a producer guarantee over rescanning a schedule when available. Keep the fitted model unchanged for the caller test.

```sh
python3 bench.py
python3 verify.py
python3 analyse.py
```

The analysis uses NumPy. The scripts use the common Linux build helpers and overwrite their own data files. No claim about the cheapest compiler level follows from this two-level comparison.

## 3. Establishing ownership in the caller

**Aim.** Does moving the last read of the original array ahead of the update help the entire pipeline? The [caller](Sparse/Caller.lean) either computes the same digest after or before the call, or passes both arrays to a downstream consumer. Generated C preserved the order. With the third caller, comparing current and snapshot is meaningful, but removing the original would change the interface.

**Method.** The same Core.c hash and O1/O3 settings as piece 2 were used. Native tests compare entire arrays at eight sizes including zero and the stride boundary. [The timing driver](callers.py) checks both digests independently, with shuffled rounds (seed 728) and the same interval rule. Schedule preparation is amortised outside timing. The outer clock spans array construction, both digests, optional validation, update and array disposal. It includes the inner clock reads. The input builder reserves capacity. A separate diagnostic checked every push for sufficient capacity and unique storage and every write for copying. The compiler did not remove the retained alias.

**Results.** O3, 32768 elements, 2048 writes. Medians in µs. Each cell gives update / whole pipeline.

| Caller | Snapshot | Current | Checked | Array copies for current |
| --- | ---: | ---: | ---: | ---: |
| Summary after | 26.12 / 446.48 | 26.79 / 447.13 | 54.04 / 474.06 | 1 |
| Summary before | 46.31 / 443.37 | 13.01 / 412.56 | 40.11 / 445.21 | 0 |
| Both arrays required | 26.16 / 445.57 | 26.45 / 444.09 | 55.59 / 476.01 | 1 |

With the summary first, the current kernel saved a paired 13.69 µs against the predicted 14.75 µs. The whole pipeline saved 32.75 µs, ratio 0.927 [0.894, 0.941]. The snapshot control cost 20.22 µs more inside the update but the overall ratio was 0.992 [0.982, 1.014]. Dropping the old array now fell inside the inner clock. On the checked path the overall interval [0.925, 0.959] crossed the 5% decision threshold. At 256 elements the early current kernel ratio was 0.54 yet the total interval [0.930, 0.962] also crossed that threshold.

**A failed prediction.** With 32768 dense writes, moving the summary first still removed one copy but increased current update time by 48.25 µs instead of saving 14.75 µs. The total ratio was 0.961 [0.944, 0.970]. At O1 the total change was negligible under our rule [0.953, 0.963]. A [separate diagnostic](releases.py) used a scratch copy of the pinned header to count last references immediately before the element decrement. With unique current, all 32768 overwrites released the last reference to the old boxed value. With a live snapshot, zero did. This identifies work moving across the timing boundary. It cannot apportion the entire slowdown to deallocation.

**Conclusion.** Move the summary earlier for sparse updates when the caller needs only the summary. For required snapshots prefer the reference unless other measurements justify a change. The pipeline did not create a replacement array copy upstream. One rather than two large backing arrays were needed during an early current update, saving about 256 KiB of simultaneous pointer storage at length 32768. This is an estimate from storage reuse, not a whole-process memory measurement. Test a term for last-reference writes on fresh schedules before using the model for dense calls.

[Raw samples and events](data/pipeline.csv) · [Comparisons](data/caller-results.csv) · [Element probes](data/releases.csv) · [Build](data/pipeline-build.txt)

```sh
python3 callers.py
python3 releases.py
python3 callers.py --analyse
```

### Follow-up — does pricing last-reference writes fix the model?

**Aim.** Test the explanation suggested by the dense caller reversal. Refit current on the original training data with one extra term for each overwrite of a separately boxed last reference. Predict that count as the number of writes on distinct schedules with unique input and zero otherwise. A write may be correlated with other ownership-dependent costs, so the fitted coefficient does not isolate allocator time.

**Results.** The new term was 2.64 ns per such write at O1 and 2.24 ns at O3. On new lengths 2048, 16384 and 65536, strides 1, 2 and 8 and both ownership regimes, median absolute relative error for current fell from 20.7% to 1.7% at O1 and from 18.8% to 2.9% at O3. The runtime estimate passed the [predeclared test](NOTES.md).

But using that estimate against the unchanged snapshot model reduced choices within 5% of the fastest from 18/18 to 9/18 at O1 and from 18/18 to 10/18 at O3. For instance, on 16384 shared dense writes the revised O3 estimate was 67.92 µs for current versus 70.61 µs for snapshot. Actual times were 66.11 and 57.53 µs. The error in the snapshot model dominated the comparison.

**Conclusion.** Retain the new term for estimating current time. Do not promote the revised pair of models to a selector. A future selection experiment should predict the paired difference directly and evaluate the cost of wrong decisions.

Run `python3 refine.py` for the [fresh observations](data/fresh.csv) or `python3 refine.py --analyse` for the [comparison](data/fresh-results.csv). The separate stride-8 check at 32768 elements is excluded from the above counts.

## 4. Changing source with a warm cache

**Aim.** Determine which assumptions, proofs and compiled artefacts survive a change of schedule or caller. The [edit runner](edits.py) creates private split and whole-module Lake projects in `.lake/changes`. Both use the actual core, theorem, caller and policy source. The split layout separates each into its own module. The whole layout concatenates the definitions into the executable module.

**Controls.** Start each of nine paired trials from the cached stride-16 early caller. Shuffle revision and layout order with seed 202. Time ordinary release `lake build` including proof checking as needed. Check mode and both digests after each edit, restore the original source, rebuild and verify it before the next edit. Exclude the reset and execution checks from timing. [Raw timings and rebuilt targets](data/edits.csv) include per-process CPU time and peak RSS. Durations include Lake scheduling. Wall and CPU ratios can differ. The [notebook](NOTES.md) explains why a pilot series was repeated.

**Contract revisions.**

| Change | Proof work and selection | What happened at 32768 elements |
| --- | --- | --- |
| No change | Reuse the fixed-stride proof and compiled code | No check or copy |
| Stride 16 to 8 | Supply a new arithmetic lemma. The general proof is unchanged | No check or copy. Predicted 24.09 µs for unique current, measured 24.74 µs on the matching schedule in the fresh O3 study |
| Repeat index zero | Prove that the old validity claim fails at length one. Change the policy to checked dispatch | One bounds scan and one duplicate check per call. The snapshot copies and releases the original |
| Preserve both results | Change the caller only. The stride justification survives | No check. The input is now shared and current copies |

The implementation record is a human-readable summary. Lean checks the evidence supplied to the static policy helper. The runtime code does not parse YAML. The revised policies and proofs were written by hand in the runner. Their authoring cost was not timed. The repeat policy deliberately exercises the general fallback. A producer that always knows its schedule repeats could select the snapshot directly.

```sh
python3 edits.py
python3 edits.py --analyse
```

**Results.** Medians in milliseconds. Intervals are paired split/whole wall-time ratios. [Summary](data/edit-results.csv) · [Selection and ownership probes](data/edit-probes.csv)

| Change | Split wall | Whole wall | Split CPU | Whole CPU | Wall ratio and interval |
| --- | ---: | ---: | ---: | ---: | --- |
| Unchanged | 134 | 134 | 35 | 34 | 1.001 [0.995, 1.006] |
| Stride | 539 | 737 | 508 | 649 | 0.733 [0.726, 0.843] |
| Repeat | 539 | 736 | 504 | 637 | 0.740 [0.732, 0.847] |
| Required snapshot | 437 | 639 | 378 | 632 | 0.682 [0.595, 0.685] |

All 72 final builds passed. In the split layout schedule changes rebuilt Policy and the executable's Lean module. Lake reused the executable module's identical native object in these cases. The caller change rebuilt the executable module and its object. All edits relinked. The general proof, core and caller library stayed cached. In the single module every edit repeated elaboration of all definitions and proofs. Neither layout rebuilt anything on a no-change build.

**Conclusion.** Separating stable evidence from the changing invocation saved work on all three edits. The useful contract fields were the schedule obligation, the separate ownership expectation and links to evidence with the workload attached. Changing the stride needed a local proof. Requiring the original invalidated a performance prediction while leaving correctness intact. I kept revision details in this report and condensed the working record after the edits.


## What to test next

Prioritise selection using information already available to the producer and caller. Compare a static choice, a runtime validator and a rule that predicts the **difference** between complete pipeline costs. Include the cost of finding out whether the rule applies. A useful control is a caller that always uses the snapshot when it cannot prove distinctness. Keep the cached module layout.

Reserve new caller patterns and write densities for evaluation. Report excess time relative to the fastest eligible choice and keep a simple baseline when uncertainty spans parity. The timing revision above improved one estimate but lost decisions against the unchanged snapshot model. Optimising that decision directly is a better next test than adding more inputs to the absolute time model.

These results apply to this Lean release, separately boxed UInt64 values, precomputed lists and one boost-enabled x86-64 host. The clocks include harness costs, especially visible on zero or single writes. No general claim about cache behaviour, a different representation, concurrent sharing or other hardware follows.
