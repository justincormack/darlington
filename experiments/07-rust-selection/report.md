# Experiment 07 — Static choices in the Rust activity grid

[Experiment 06](../06-rust-grid/report.md#fresh-evaluation-065) identified
two costs in the ordinary owned-vector service. We investigate decoding
and retention in that order. [Decisions and reserved cases](NOTES.md)
precede measurement. The crate builds the new code with the Cargo
`selection` feature. Its original variants remain available as controls.

## 07.1 — Read IDs from the packet buffers

**Aim.** Determine whether avoiding the temporary vectors of native-width
IDs saves time after charging the work it moves into updates.

**Contract.** Both producers supply immutable buffers that live through
the stream. [Borrowed](../06-rust-grid/src/borrowed.rs) groups twelve
fragments by tag in arrival order. The constructor rejects incomplete
words, invalid tags or overfilled pairs. Twelve successful insertions
imply exactly two fragments for each of six intervals, including empty
fragments. A slice of four-byte arrays needs only byte alignment. Rust
ties its lifetime to the packet storage through the associated message
type. This would constrain a network caller wanting to recycle receive
buffers earlier. The experiment has resident input on both paths.

Each interval still validates **both** fragments before writing. A bad
suffix rejects the entire interval while still producing its reports.
A single set of marks spans the pair, so retransmission counts once.
These are the atomicity and distinct-update requirements from the Lean
work. Lifetimes alone establish neither. The same producer, saturating
increment, scan, marks and reporting code serve both paths. Concrete
generic calls select the implementation outside the clock. The normal
wire-format checks remain inside it.

**Evidence.** [45 cases](data/decode-cells.csv), including earlier 06
workloads. Times in µs per six-interval stream are means of per-case
medians. The last column gives the paired borrowed/idiomatic ratio and
its band. The repeat rows reuse three 06 mixed geometries at left 1.

| Caller and reports | Idiomatic | Borrowed | Ratio [low, high] |
|---|---:|---:|---:|
| Early, distinct | 225.6 | 86.8 | 0.386 [0.371, 0.386] |
| Early, mixed | 191.6 | 69.1 | 0.364 [0.356, 0.367] |
| Early, repeat | 309.3 | 118.8 | 0.382 [0.366, 0.395] |
| Required, repeat | 395.2 | 238.9 | 0.606 [0.593, 0.616] |
| Audit, repeat | 453.0 | 245.9 | 0.545 [0.524, 0.554] |
| Audit, scheduled | 98.1 | 100.2 | 1.025 [1.003, 1.039] |

At width 4095 with dense distinct IDs and early release, setup fell from
520 to 24 µs. Update **rose** from 153 to 202 µs. Complete time fell from
770 to 247 µs. [Allocation requests](data/decode-alloc.csv) fell from 25
to 13, cumulative bytes from 2,817,744 to 459,024 and peak live bytes
from 1,867,320 to 294,840. The twelve avoided requests are consistent
with allocating and growing six buckets. Cumulative bytes include the
full new size of reallocations. Peak excludes the resident wire and
allocator overhead. The probe uses the system allocator in a separate
process and checks that all counted storage is released.

In the [linked build](data/decode-build.txt) the borrowed apply function
has two validation loops at offsets +0x40 and +0x70. Each loads a 32-bit
word, compares it with the length and advances four bytes. The second
pass still compares the index with the length before testing the mark
(+0x1f2 and +0x20f). The typed slices avoided unpacking into vectors.
They did not eliminate all checks.

**Conclusion.** Carry borrowing forward for external packets. The large
effects are concentrated in dense cases. For early stride 16 the four
ratios were 0.98–0.99. All three scheduled groups cost about 2–3% more
despite identical scan logic. Keep the scheduled reference available.
Large setup and release changes for required snapshots and the remaining
155 µs audit update on repeat traffic warrant allocator controls.

## 07.2 — Keep snapshot storage until the batch ends

**Aim.** Separate the price of copying mandatory originals from the cost
of allocating them. A caller with several streams of the same shape
can reuse storage after each consumer finishes.

**Implementation and limits.** The [batch caller](../06-rust-grid/src/lib.rs)
chooses reuse with a const parameter. Both paths borrow reports. Fresh
storage uses the original clone and release points. Reuse keeps one slot
for Required, read after each update, or two for Audit, read only after
all six intervals. The next snapshot overwrites a consumed slot using
`Vec::clone_from`. Both still copy six or two full grids per stream,
respectively, including before empty or rejected intervals. The current
grid is rebuilt every time. This is valid for the synchronous consumers
here. Overlapping readers would require a different ownership contract.

Batches contain one or eight repetitions of the same resident stream.
Each starts with empty storage and pays for the final drop. A Rust test
also changes the stride across calls, checks every retained cell and
compares the digest to Owned to catch stale snapshots. Timed repetition
alone could miss that bug. [Linked symbols](data/archive-build.txt)
show separate fresh and reuse instances of the same stream function.

**Results.** Mean µs per stream across four geometries, paired
reuse/fresh ratios. The right column repeats the comparison with both
`MALLOC_MMAP_THRESHOLD_` and `MALLOC_TRIM_THRESHOLD_` set to 2 MiB
in the same binary. [Default](data/archive-mix.csv) and
[raised thresholds](data/thresholds-mix.csv) have the full phase data.

| Caller, reports | Streams | Fresh | Reuse | Default ratio [low, high] | Raised ratio |
|---|---:|---:|---:|---:|---:|
| Audit, scheduled | 1 | 166 | 204 | 1.215 [1.194, 1.262] | 0.998 |
| Audit, mixed | 1 | 287 | 362 | 1.252 [1.226, 1.286] | 0.995 |
| Required, mixed | 1 | 295 | 296 | 1.009 [0.999, 1.014] | 0.995 |
| Audit, scheduled | 8 | 167 | 127 | 0.759 [0.747, 0.780] | 1.002 |
| Audit, mixed | 8 | 287 | 180 | 0.626 [0.619, 0.637] | 1.000 |
| Required, scheduled | 8 | 175 | 123 | 0.706 [0.693, 0.715] | 0.998 |
| Required, mixed | 8 | 296 | 181 | 0.610 [0.606, 0.617] | 0.999 |

For eight audited mixed streams at width 4095, stride 16, reuse removed
21 requests and cut cumulative bytes from 7,343,104 to 3,673,312.
[Peak live bytes](data/archive-alloc.csv) stayed at 819,096. Slots
remain live longer. Update fell from 128 to 36 µs and release from
21 to 4 µs per stream. In contrast, a single Required stream cut
requests from 17 to 13 but showed little time benefit. At width 512
the eight-stream ratios were near parity for both callers.

**Why could equal allocations be slower?** At width 4095, stride 16,
one audited mixed stream requested identical storage on both paths
yet took 191 vs 266 µs. Fresh drops snapshots before the working grid.
Reuse drops the grid first. Separate [strace runs](data/archive-memory.csv)
with two versus one measured batches after identical warmup show
an extra 524,288 vs 786,432 bytes of downward program-break movement
per added batch. With eight streams the corresponding amounts are
4,194,304 vs 786,432 bytes. This measures changes in the heap boundary,
not RSS or the number of bytes copied.

A [private build](data/order-build.txt) reversed only the fresh drop
order. Both paths then gave [786,432 bytes](data/order-memory.csv)
for one stream and [275 vs 277 µs](data/order-cells.csv). Across
one-stream audit groups the paired ratios became 1.001 and 0.999.
The rebuild also changed reporting times, so compare within builds.
At width 8191, eight audited scheduled streams were a counterexample
to blanket reuse, 233 vs 267 µs. Only reuse showed an extra 1 MiB
heap contraction. With [raised thresholds](data/thresholds-memory.csv)
neither case showed contraction and the timing gaps disappeared.
This supports an allocator-dependent explanation. It does not isolate
the two thresholds or predict another allocator.

**Conclusion.** Reuse is a candidate for repeated retained streams
under the default allocator. Keep fresh storage for standalone calls.
The workload model needs batch size, allocation policy and release
order alongside total bytes. There is little evidence for a
general-purpose pool. The three runs checked 2,240 timed batches.
Reproduce with `python3 study.py archive`, then stages `thresholds` and
`order`, each in a separate process with strace available. As before,
`--analyse` reads the saved rounds without timing.

## 07.3 — Fresh evaluation

**Aim.** Test whether knowledge of the producer and caller pays for
keeping multiple implementations. The [frozen choices](NOTES.md)
use idiomatic scheduled scans and borrowed external input for Early.
Required and Audit use borrowing with reuse for both formats. These
are concrete generic calls available at the known call sites. The score
selects their paired observations offline. There is no fourth binary,
runtime classification or dispatch. All implementations accept all
tested packets, including duplicates and invalid IDs.

The reserved set crosses three geometries with three callers and
scheduled, distinct and mixed reports. Each batch contains eight
streams with default glibc settings. [Raw samples](data/fresh.csv),
[phase medians](data/fresh-cells.csv), [allocation probes](data/fresh-alloc.csv)
and [scores](data/fresh-score.csv) cover all 27 cases. Times below
are µs per stream, weighting cases equally. Larger grids consequently
contribute more elapsed time to the overall ratios.

| Policy | Scheduled (9) | External (18) | All (27) | Paired vs idiomatic [low, high] |
|---|---:|---:|---:|---:|
| Idiomatic | 70.25 | 281.00 | 210.75 | 1.000 |
| Borrowed, fresh snapshots | 70.49 | 152.84 | 125.39 | 0.597 [0.590, 0.600] |
| Borrowed, reuse | 73.97 | 105.64 | 95.09 | 0.452 [0.449, 0.455] |
| Frozen choices | 73.99 | 105.61 | 95.07 | 0.451 [0.448, 0.455] |

**Decision quality.** The frozen choices saved about 55% overall.
Borrowing alone accounted for about 40 percentage points. Signed
regret against the best fixed mean, borrowing with reuse, was −0.015%.
The paired ratio was 0.9998 [0.9962, 1.0011]. There is no useful
evidence for an additional selector. Early has no slots to save, so
even fixed reuse already avoids unnecessary storage in that caller.

**Failures.** All twelve external cases at widths 2305 and 6143
cleared the 5% margin. None of the six external cases at width 769
did. The audited mixed case there cost 5.3% more [4.2%, 5.7%].
Scheduled scans as a group cost 5.3% more [3.7%, 7.1%]. For scheduled
Audit alone, mean regret against idiomatic was **15.7%**, paired ratio
1.149 [1.098, 1.216]. At width 6143 reuse took 152 vs 128 µs and
update alone took 69 vs 48 µs. [Follow-up traces](data/fresh-memory.csv)
found 768 KiB of heap contraction per extra batch only with reuse.
At width 2305 the equivalent loss was 81 vs 71 µs with 288 KiB
of contraction. The frozen rule overgeneralised the development
average for scheduled traffic. We have left its score unchanged.

**What to retain.** Use borrowed decoding when packet storage is available
through processing. The extra pass and sparse cases limit its payoff.
Reuse is an option for repeated external streams with synchronous
snapshot consumption on the measured allocator. Prefer fresh snapshots
for isolated calls and keep them as the scheduled default pending
further evidence. That last recommendation uses the evaluation results
and needs a new workload before claiming a validated gain. Runtime
checks of density or allocator state have no demonstrated role here.

## Measurement and reproduction

The [runner](study.py) reuses the 06 application, corpus and independent
Python oracle. Each build record includes compiler, flags, machine,
affinity and binary hash. Here rustc 1.99.1, LLVM 23.1.1, Cargo release
defaults, x86-64 Linux, Ryzen 7 255 and glibc 2.41 apply. CPU 4 was
pinned. Per-stage CPU tick deltas record other activity. These are
warm repeated process-local measurements on one machine.

Each process warms three batches. The [raw rounds](data/decode.csv)
contain nanoseconds summed over the recorded repetitions. Setup includes
initialisation and framing, update includes saving originals, archive
reads retained grids, release drops grids. Frame destruction and timing
overhead are in total. Component medians need not add up. Five shuffled
rounds are excluded from estimates. Each of the next nine gives a ratio
of mean times across equally weighted cases in a group. We report
the median and second/eighth order statistics as a descriptive band.
[All groups](data/decode-mix.csv) and individual cases use that rule.
All 1,260 timed batches passed the digest and phase checks. The 17-case
corpus passed both producers and both variants in [68 full trace
comparisons](data/decode-traces.csv). Rust tests cover structural errors.
These checks give empirical correspondence only.

From this directory with the tooling from 06, reanalyse saved data with
`python3 study.py decode --analyse`. Omit `--analyse` to rebuild, verify
and replace measurements at the 07.1 commit. Disassembly is generated
under `../../.lake/rust07`. In `../06-rust-grid` run
`cargo test --release --locked --offline --features selection`.

The first build is preserved at `3bbcb51`. The archive and fresh runs
use the crate at `deb52d5`. The final runner also supports the one-stream
decode workload on the later crate. Use the original commit for the
original binary. To check all **4,634 timed batches** and regenerate the
group and decision tables from raw data, run the following here.

```sh
for stage in decode archive thresholds order fresh
do
    python3 study.py "$stage" --analyse
done
```

Run `python3 study.py fresh` to repeat the evaluation. The runner uses
the same release executable for all three variants and checks 102
[full traces](data/fresh-traces.csv) before timing. Its CLI accepts
`repsxstreams`, for example `4x8` for four measured batches of eight
streams each. The 06 numeric form still measures single streams.
