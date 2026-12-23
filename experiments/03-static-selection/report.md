# Experiment 03 — Static selection

## 1. What disappears?

Can a proof-carrying interface give exactly the direct call? [Predictions](NOTES.md) and
[wrapper](Static.lean) use the existing stride theorem. Run `python3 selectbench.py`
here. It generates five separate Lake builds in `../../.lake/selection/list`.
Each subdirectory retains Policy.lean, ir.txt, Policy.c, object disassembly,
linked runCase disassembly and trial. Use `nm`, `objdump --disassemble=sparse_checked`
and `cmp {direct,static}/trial` there. Add `--analyse` to regenerate just the
[summary](data/static-summary.csv) from [samples](data/static.csv).
Times are nanoseconds per batch in raw files, per invocation in summaries.
See [host](data/machine.txt). Calls include an early summary, two digests overall,
fresh inputs and lists, and final releases. We check both aggregate digests against
Experiment 02's Python model, including three warmups.

The proof disappears. The wrapper and direct policy have identical generated C
and byte-identical executables here. IR, C and the linked caller show one direct
sparse_current call with no validator or mode test. Index checks and reuse tests
remain in the loop. All paths build the same Core module with both kernels and
import the proofs. [Linked functions](data/symbols.csv) differ. Passing 1 still
calls applyUpdate, retaining the switch and all branches. The checked path
retains classify and writeFrom via the snapshot fallback even though the separate
snapshot entry disappears. The runner checks the call and symbol evidence.

| Path | 4,096 total µs | 32,768 total µs | 32,768 update µs |
| --- | ---: | ---: | ---: |
| Snapshot | 52.3 | 438 | 47.8 |
| Direct | 49.9 | 412 | 16.2 |
| Proved | 49.5 | 418 | 16.4 |
| Mode | 50.7 | 426 | 17.0 |
| Checked | 53.1 | 446 | 47.2 |

The proved update takes 34% of snapshot time at both sizes. Paired whole-pipeline
ratios of 0.940 [0.910, 0.960] and 0.953 [0.928, 0.978] straddle our practical
threshold. Validation spends the saving. Eliminating the dispatcher simplifies
the binary, but these runs give little reason to expect a large speedup from
that alone. Even identical executables give different sample medians.

## 2. Remove the list and change the caller

Does establishing validity at construction change the larger decision? Run
`python3 producers.py` here. [Range.lean](Range.lean) proves validity for any
positive stride and connects both actual tail loops to the list theorem by
induction. The driver encodes the positive stride as its predecessor. Generated
Range.c counts down and advances the index with Nat operations. The linked
caller directly invokes the loop without constructing a list or validating.
Inspect `../../.lake/selection/producer` as above. An untimed rebuild instruments
both modules immediately before lean_array_set. [Probes](data/copies.csv) at
32,768 show zero nonexclusive writes for early current and one per invocation
everywhere else, including the caller that defers a dispensable summary.

| Stride at 32,768 | List construction µs | List update µs | Range update µs | List total µs | Range total µs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 | 3.5 | 16 | 13 | 419 | 400 |
| 5 | 12.7 | 51 | 39 | 458 | 428 |
| 1 | 66.3 | 262 | 191 | 719 | 577 |

Early current medians. Range construction measured about 30 ns including clock
overhead. The update includes list traversal and release where applicable.
Simply switching the early snapshot to a range at stride 1 saved 23% [22%, 23%].
Combining the range, earlier summary and current versus the original retained
list snapshot gave paired time ratios of 0.914, 0.902 and 0.797 respectively.
The dense range current update still trails its early snapshot (191 vs 184 µs)
and the required-original current (108 µs), despite saving a copy.

[Decisions](data/decisions.csv) average per-cell median total times with the
[predeclared weights](NOTES.md). Intervals use paired round means. Excess is
relative to the best fixed binary for that layout and caller. The last column
allows choosing afresh per size and stride and is diagnostic only.

| Producer | Caller | Predicted | Saved vs snapshot µs | Excess µs |
| --- | --- | --- | ---: | ---: |
| List | Early | Current | 10.7 | 0 |
| List | Retain / required | Snapshot | 0 | 0 |
| Range | Early | Current | 4.0 | 0 |
| Range | Retain / required | Snapshot | 0 | 4.1 / 4.0 |
| Repeat / mixed | Early | Snapshot | 0 | 0 |

The two range misses are small. No fixed current choice cleared the 5% margin
across the mix. Keep the range transformation for dense producers and prefer
the simple snapshot on this mixed workload. The prediction was directional,
so there is no numeric timing error to score. At stride 16, prefixing index 0
on every input or every even seed preserves bounds for the positive lengths
tested. Only snapshot and checked are eligible. Checking costs an extra 9.5%
[6.9%, 11.3%] for known repeats and 1.0% [0.1%, 1.7%] for mixed inputs.
See [positive](data/producers.csv) and [control](data/duplicates.csv) batches
and [all contrasts](data/producers-summary.csv). Use `--analyse` for analysis only.

## 3. What does the proof cost?

Run `python3 proofcost.py`. Five shuffled repetitions each start with an empty
Lake build directory and a warm installed toolchain. The cached build makes no
edit. Check runs Lean on Policy alone with cached imports and no code generation.
Then the same sequence of incremental builds changes stride 16 to 8, changes
to stride 16 over the first n−1 elements and restores the full range while
requiring both arrays. [Raw times and source sizes](data/proof.csv).

| Policy | Lines | Clean ms | Cached ms | Check ms | Stride ms | Boundary ms | Caller ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 13 | 1143 | 136 | 121 | 539 | 539 | 537 |
| Local | 18 | 1548 | 135 | 133 | 540 | 539 | 537 |
| Reused | 15 | 1754 | 136 | 123 | 540 | 542 | 539 |

Medians include process startup. Local adds Static and Sparse.Proof to Core
and Caller. Reuse also builds Sparse.Range including the loop proofs. The cold
penalty includes those dependencies. Ordinary incremental builds resolve little
difference. Reuse saved about 10 ms of standalone checking versus local here.

Discovery was a one-off adaptation of stride_valid. For a variable stride we
needed the division inequality before omega. A literal change needs the new
stride in the proof. The local omega argument survived the shortened boundary,
while reuse needed two lines weakening the bound. Caller changes required no
proof work. Authoring time was not instrumented. Prepending two zeros fails
at Nodup locally and at the schedule argument on reuse (see invalid.log under
`../../.lake/selection/cost/{local,reuse}`). A direct unguarded call would
still compile. Preserve the proved interface where producer validity matters.

For the next study keep a single schedule representation in comparisons.
The range change alone can conceal differences in release cost. Recheck both
densities and both ownership obligations before recommending a default.
