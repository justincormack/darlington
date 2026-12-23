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
