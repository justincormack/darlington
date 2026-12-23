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

## 09.2 — What does code inspection predict?

**Aim.** Challenge each proposed check on both sources at all four
profiles. [Emission](emit.py) requires a byte-identical rebuild of the
timed binary before asking rustc for additional MIR and LLVM IR. Extra
emission changed the hashes of the six ordinary release executables.
The explicit profiles matched. [Identities and emission wall times](data/a-emit.csv)
keep those artefacts separate. Assembly observations use the actual
timed binaries. [Signals](signals.py) are specific to this toolchain
and x86-64 target. Rerun `python3 emit.py a`, `python3 study.py code`,
`python3 placement.py` and `python3 signals.py a` after 09.1.
`python3 study.py code --analyse` verifies the 2,016 stored batches.

### Stable and conditional findings

| Property | Evidence and scope | Decision |
|---|---|---|
| ID materialisation | [Probe](data/a-alloc.csv) at width 4095, early distinct. Borrowed requested 459,024 bytes in 13 requests at both strides 1 and 16 in every profile. Owned requested 2,817,744 and 606,480 bytes in 25 requests. | Check density sensitivity at fixed width for the resident producer. |
| Decoder calls | Ordinary Borrowed release has only a memcpy call in the linked decoder. Owned reaches RawVec reserve. Deliberately collecting each pair added six requests, reaching 2,031,504 dense bytes. The release check flagged extra calls for review. | Check the known release shape. Missing symbols and unrecognised transfers require investigation. No general allocation proof. |
| Traversal and bounds | MIR for Borrowed apply shows positions, a validation fold and once. Release IR has three byte-aligned 32-bit load sites. Linked validation and update both compare the index. At explicit O3 loads also occur in separate try_fold and once code. | Direct word reads survived. A count of checks inside apply alone would misclassify out-of-line code. No bounds-elimination claim. |
| Reduction | In [all measured builds](data/a-signals.csv) release and explicit O3 have a vector reduction in rectangle IR and four linked paddq sites. O1 and s lack these signals. The equivalent fold edit preserved that distinction. | Keep the vector check for these profiles. It cannot establish a speed guarantee. |

Representative excerpts from Borrowed ordinary release. The first group
is the validation loop, the second the subsequent marked update.

```asm
1c150  mov (%r12,%rcx,1),%edx
1c154  cmp %rdx,%r14
1c157  jbe 1c223
1c15d  add $0x4,%rcx

1c31f  mov (%r12),%edi
1c323  cmp %rdi,%r14
1c326  jbe 1c3d2
1c32c  cmpb $0x0,(%r15,%rdi,1)
```

In the [control mix](data/code-mix.csv), the 08 iterator edit left mean
release update time at about 80 µs for distinct reports. Under explicit
O3 it rose from 119 to 148 µs. Both had out-of-line iterator code and
the edit changed its shape. We cannot isolate the cost of any one
check. The deliberately collected release control took 147 vs 106 µs
per distinct stream. Its scheduled scans actually sped up, a warning
that editing unrelated code can move the hot path.

### Follow-up on scheduled scans

[Changing only the linker build-ID note length](placement.py) produced
four placements with matching normalised rectangle instructions.
[Raw trials](data/placement.csv) locate the first paddq at offsets
7, 23, 39 and 55 modulo 64. At width 2305, the first three took
33 µs for queries, the last 52 µs. At width 4095 the corresponding
values were 77 and 121 µs. Repeating offset 55 reproduced the slower
times. This accounts for the scale of the scheduled reversal without
a decoder change. It does not identify a particular hardware cause or
justify a permanent alignment rule. No layout tuning enters the rankings.

**Frozen for B.** Carry ordinary Owned and explicit O3 Borrowed forward,
with explicit O3 Borrowed as the original overall build choice. Start
the changed application at ordinary release. Test the old decode signal,
allocation prediction and rectangle check before interpreting changed
code. The release profile remains an eligible alternative. Keep build
and runtime rankings separate. There is no compelling evidence for
special compilation units or a custom optimiser.
