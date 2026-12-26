# B · Sparse updates

**Aim.** Hold the source of indices and the rest of the caller fixed. Does reading the current value instead of snapshotting still help after charging preparation, copies and destruction?

**Claim.** [Batch.lean](Batch.lean) imports the actual [Experiment 02 kernels](../../02-property-driven-updates/Sparse/Core.lean) and [proof](../../02-property-driven-updates/Sparse/Proof.lean). It discharges distinctness and bounds for every size with either `stride16` or `List.range`. [Length.lean](Length.lean) proves that the original producer prepares exactly that many elements and both update modes give identical arrays on these schedules for every seed. No runtime validator is needed for these two producers. A duplicate increment on zero instead gives 1 versus 2. The inherited checks exercise duplicate fallback, invalid suffix rejection and wraparound. The Lean theorems cover neither the IO consumer nor compilation, actual storage reuse or arbitrary input schedules.

**Measurement.** The [original pipeline](../../02-property-driven-updates/Sparse/Caller.lean) prepares a fresh boxed array per repetition. In generated C, `l_Sparse_required` increments the input reference before calling `l_Sparse_applyUpdate` and passes both arrays onwards. `l_Sparse_early` digests first and transfers its reference. The measurement includes both digests, inherited clock reads, allocation and release, plus one schedule construction per batch. No producer or ownership edits between modes. The two links differ by 32 bytes of text padding before the Lean objects. Use one link per process with `initB()` once and `runB(fast, profile, seed, reps)` on the same thread. The wrapper rejects out-of-domain codes.

**Results.** Current / snapshot, median of 15 shuffled pairs per cell on CPU 4 after warm-up. One of 240 [pairs](pairs.csv) registered CPU 12 activity at tick granularity and all are retained. A Python oracle independently checked the pre/post digest on each warm-up seed. Both modes returned equal digests for all timed batches.

| Profile | n | Schedule | Caller | Reps | Link 1, seeds 34021 / 34043 | Link 2, same seeds |
| --- | ---: | --- | --- | ---: | --- | --- |
| 0 | 32768 | stride 16 | early | 5 | 0.9362 / 0.9264 | 0.9350 / 0.9337 |
| 1 | 32768 | stride 16 | required pair | 5 | 1.0002 / 0.9989 | 1.0009 / 0.9974 |
| 2 | 32768 | dense | early | 3 | 0.9864 / 0.9841 | 1.0082 / 1.0078 |
| 3 | 1024 | stride 16 | early | 150 | 0.9390 / 0.9394 | 0.9368 / 0.9371 |

**Conclusion.** Only sparse updates under early consumption meet the 5% benefit threshold. Direction on dense inputs differs between placements. No class pair clears the pilot's ten percentage point change criterion. The other primary case must provide that contrast.

**Reproduction and effort.** In this directory run `taskset -c 4 ./build.sh` to recheck proofs and rebuild the [recorded links](build.txt). Run `python3 pilot.py` to replace the timings. Work began at about 18:55:10 UTC, December 26, 2026. A three-profile smoke build checked the ABI before adding the smaller size. The four-profile build completed at 18:56:12, pilot at 18:56:42 and the additional preparation proof and byte-identical link rebuild at 18:57:12. One proof exploration exposed the preparation fold before adding a size lemma. Each clean standalone build including the inherited tests took about 2.4 seconds. Earlier development costs are inherited.
