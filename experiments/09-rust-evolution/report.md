# Experiment 09 — Rust compilation and application evolution

[Plan and decisions](../../experiment-09-rust-compilation-and-evolution.md)
at `d2256fb`. A uses the application at `9e1e281`. Both sources use
fresh snapshots and a single stream, even for Audit. No tuning uses
the 27 reserved cases.

## 09.1 — Can a cheaper build meet the ordinary runtime target?

**Aim.** Separate the effect of borrowing external IDs from compiler
settings and the cost of keeping alternative implementations.

[Builds](compile_grid.py) use private copies with identical library
sources including the selection feature. The executable retains one CLI
arm, instantiating the chosen service with and without trace output.
The unchanged application retains six arms. [Compiler commands and
symbols](data/a-build.txt) record both crate invocations, source hashes
and linked instances. Ordinary Cargo release is the reference. The other
profiles set LTO off and 16 codegen units explicitly. Thus comparing
ordinary release with explicit O3 changes more than one setting.

[Measurements](study.py) use 07's three known evaluation geometries,
three callers and scheduled, distinct and mixed reports, equally weighted.
Each process warms three streams and measures 12 repetitions at width
769 or four otherwise. Five preliminary shuffled paired rounds precede
nine estimation rounds. The time column averages case medians. Ratios
use paired round means and show the median and eighth ordered value.
The latter must be at most 1.05 relative to ordinary Owned. CPU 4 was
pinned on a Ryzen 7 255, rustc 1.99.1 on x86-64 Linux. A pilot overlapped
build and timing processes. We replaced both series sequentially.

| Implementation | Profile | µs/stream | Ratio | Eighth | Clean ms | Edit ms | Pass |
|---|---|---:|---:|---:|---:|---:|---|
| Owned | release | 205.4 | 1.000 | 1.000 | 478 | 444 | yes |
| Borrowed | release | 134.4 | 0.657 | 0.658 | 465 | 431 | yes |
| Owned | 1 | 291.9 | 1.424 | 1.430 | 407 | 375 | no |
| Borrowed | 1 | 234.1 | 1.140 | 1.144 | 400 | 369 | no |
| Owned | 3 | 234.5 | 1.143 | 1.147 | 445 | 416 | no |
| Borrowed | 3 | 150.7 | 0.733 | 0.738 | 440 | 406 | yes |
| Owned | s | 308.5 | 1.499 | 1.508 | 416 | 382 | no |
| Borrowed | s | 233.0 | 1.133 | 1.138 | 407 | 373 | no |

**Results.** Only ordinary release qualified for Owned. Borrowed at
explicit O3 gave the cheapest qualifying clean and edit builds, saving
38 ms each against that reference. At ordinary release, borrowing cut
setup from 93 to 23 µs while update rose from 65 to 67 µs. The
[groups](data/a-mix.csv) show a cost hidden in the aggregate. Borrowed
release took 13% longer on scheduled traffic and about 40% less on
both external groups. The [case results](data/a-cells.csv) show the
largest scheduled loss at width 2305. Investigate that in 09.2.

[Five build trials](data/a-build.csv) include Cargo startup and linking.
Unchanged builds ran no rustc and took about 12 ms. The equivalent
wrapping-fold edit rebuilt library and binary on every trial. Release
with all arms took 931 ms clean and 895 ms edited. Its 580,528-byte
executable compares with 498,960 bytes for Borrowed alone. Library
object bytes are summed archive members. Cargo does not retain the
binary's intermediate objects here. CPU time and peak RSS are recorded
for whole commands. We cannot assign a reliable separate linker cost.

**Conclusion.** Borrowing enabled a modest build saving on this mix.
Neither low optimisation nor size optimisation met the target. Keep
ordinary release as the fastest measured Borrowed profile and explicit
O3 as the build-cost choice. First test how stable the generated code is.

Reproduce here with `python3 compile_grid.py a`, `python3 study.py a`
and `python3 rank.py a`, sequentially. This requires the repo history,
pinned Lean and Rust, Python 3.13 and GNU binutils. Sources and binaries
under `../../.lake/rust09` are regenerable. To check the stored
[3,024 batches](data/a.csv) against the Python oracle, use
`python3 study.py a --analyse` then rerun the [ranking](rank.py).
The [checks](data/a-checks.csv) identify the binaries tested on all
17 full traces and 27 timed inputs before measurement.
