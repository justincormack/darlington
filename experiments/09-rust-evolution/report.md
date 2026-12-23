# Experiment 09 — Rust compilation and application evolution

[Plan and decisions](../../experiment-09-rust-compilation-and-evolution.md)
at `d2256fb`. A uses the application at `9e1e281`. Both sources use
fresh snapshots and a single stream, even for Audit. No tuning uses
the 27 reserved cases.

**Main result.** On the [reserved evaluation](#reserved-evaluation),
partially borrowed decoding with explicit O3 gave the cheapest qualifying
build. Ordinary release with the same receiver ran fastest. The Lean
artefacts were reused unchanged. The compiler settings that just qualified
for Owned on development missed the reserved target.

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

## 09.3 — Recycle six receive slots

**Aim.** Change a lifetime assumption behind the speedup without changing
the reports. Compare two implementations that can actually run after
the first six packets have been overwritten.

The opt-in [receiver](../06-rust-grid/src/receiver.rs) gives the grid
a receiver and an opaque feed. Only transport reads the replay fixture.
Six vectors are cleared and refilled in order, preserving capacity
where possible. Both paths allocate their storage per stream and pay
for the same receipt operation. Allocation, receipt, retention, decoding
and initialisation are in setup. Destruction of receiver storage is in
total time, outside the old release phase. Scheduled traffic uses one
delivery. Both external deliveries must pass framing before the first
update. A malformed delivery can fail early.

- Owned appends words to six ID buckets before permitting refill. Its
  old decoder now shares the append and finish operations.
- Borrowed copies the first delivery into the front half of a twelve-slot
  array before refilling the back half. The resulting contiguous packet
  list is the original wire in arrival order. The existing decoder,
  `positions` iterator, `apply` method and mark loop still work. Returned
  views borrow receiver storage independently of the fixture. A Rust
  test drops the fixture before reading views and reuses the receiver
  with shorter fragments.
- The [failed alternative](conflict.rs) keeps the original slice across
  refill. Rust rejected it with E0502. No unsafe extension was needed.

### Revalidation

[Replay](replay.py) builds the resident and changed applications in the
same directories. It checks hashes of both 08 input encodings, then adds
five cases covering pairs in one delivery, different tags on refill,
unequal lengths, empty fragments, duplicates before invalid IDs and a
malformed final packet. The Rust observer replaces the direct decode
call with a receiver and a read. The compiled Lean oracle is unchanged.

All three implementations agreed on the 7,505 batches under the 08
contract, including ordered IDs, acceptance and every intermediate cell.
The old diagnostic differences remained the same. Each revision passed
136 service traces. Saving the first delivery **after** overwriting it
in a private faulty build changed 7,451 results relative to the correct
receiver, including all four new well-framed cases. These differences
include structural errors and diagnostics. The [record](data/replay.json)
also contains compiler rejection, build times and artifact identities.
The physical reconstruction and absence of stale reads in Rust have
test and inspection evidence. The Lean proofs concern the complete wire.

### Where the copy costs land

The [split study](data/delivery.csv) holds the logical ID sequence and
packet order fixed. For each pair put approximately 1/8, 1/2 or 7/8
of its IDs in the first delivery. Run Early with zero rectangle queries
at the three development widths. At width 6143 with mixed reports all
three splits received 327,720 bytes. Owned kept 655,416 logical bytes of
decoded IDs. Borrowed kept the first delivery's bytes beyond the six
receive slots. These payload counts exclude spare capacity. The separate
[system allocator probe](data/b-alloc.csv) includes allocations made for
the entire stream, excluding the common replay fixture.

| First share | Borrowed retained bytes | Peak live bytes, Owned / Borrowed | Owned µs | Borrowed µs | Paired ratio |
|---|---:|---:|---:|---:|---:|
| 1/8 | 40,966 | 1,392,658 / 778,215 | 510 | 134 | 0.265 |
| 1/2 | 163,858 | 1,359,880 / 868,329 | 347 | 317 | 0.911 |
| 7/8 | 286,754 | 1,884,234 / 1,024,003 | 272 | 404 | 1.491 |

**Conclusion.** Copy volume predicted retained payload but missed a
ranking reversal. Raising both glibc mmap and trim thresholds to 2 MiB
in the [same binaries](data/high-cells.csv) narrowed these times to
144–148 µs for Owned and 135–138 µs for Borrowed. Both implementations
change allocation patterns with split. The comparison does not isolate
a single allocator mechanism. Lower peak storage alone did not guarantee
a faster service. No split classifier is warranted.

In the 06 crate run `cargo test --release --locked --offline --features recycle`.
Omitting the feature retains resident input. From this directory run
`python3 replay.py`, `python3 compile_grid.py b`, then `python3 study.py split`
and `python3 study.py high`. Run `python3 study.py b` and `python3 rank.py b`
for the development comparison. Generate inspection copies and probes
with `python3 emit.py b`, `python3 signals.py b` and `python3 split_cost.py`.
The [development ranking](data/b-rank.csv) and [frozen decisions](NOTES.md)
precede final evaluation.

## 09.4 — What survived the change?

**Aim.** Test the earlier choices on the revised service and price
the repairs. Score the choices fixed in [the decision record](NOTES.md)
at `db75bbf` before opening the reserved set. No tuning followed.

### Development results

On the known mix, ordinary Owned went from 205.4 µs resident to 201.9 µs
with receipt included. Ordinary Borrowed went from 134.4 to 175.1 µs.
These are separate runs with different binaries and allocation patterns.
Subtracting them would not isolate the cost of a copy. Within each run,
the relative advantage of borrowing at release fell from about 34% to 13%.
The [phase data](data/b-mix.csv) show why the original setup estimate
was stale. Borrowed setup now includes reception and retention, rising
from 23 to 51 µs. Its update phase also rose from 67 to 73 µs.

The [build comparison](data/b-rank.csv) still favoured explicit O3
Borrowed at 479 ms clean and 446 ms edited. Both source variants at
explicit O3 qualified on development. The Owned result at 1.048 for
the eighth ratio only narrowly cleared the 1.05 cut. Ordinary Borrowed
remained fastest to run. The all-variant release build took 1,070 ms
clean and 1,034 ms edited.

### Reserved evaluation

The 27 new cases use three reserved shapes, balanced fragments, three
report modes and three callers. Each candidate runs on the recycled
receiver. The reference is concurrent ordinary Owned. The previous
205.4 µs reference concerned a different workload and producer.
[Raw trials](data/fresh.csv), [individual cases](data/fresh-cells.csv),
[groups](data/fresh-mix.csv) and [decision scores](data/decisions.csv)
retain all results. Times are means of cell medians. Paired ratios show
the median and second/eighth order statistics from the nine estimates.

| Source and profile | Clean / edit ms | Known µs | Reserved µs | Reserved ratio [low, high] | Qualified |
|---|---:|---:|---:|---:|---|
| Owned release | 572 / 538 | 201.9 | 269.2 | 1.000 | yes |
| Borrowed release | 555 / 518 | 175.1 | 222.9 | 0.828 [0.821, 0.833] | yes |
| Owned 1 | 433 / 402 | 290.2 | 377.2 | 1.403 [1.393, 1.406] | no |
| Borrowed 1 | 428 / 396 | 267.6 | 340.7 | 1.265 [1.254, 1.274] | no |
| Owned 3 | 485 / 453 | 209.4 | 284.4 | 1.059 [1.042, 1.065] | no |
| Borrowed 3 | 479 / 446 | 198.8 | 257.9 | 0.955 [0.952, 0.966] | yes |
| Owned s | 438 / 406 | 303.7 | 393.7 | 1.462 [1.453, 1.486] | no |
| Borrowed s | 432 / 398 | 274.5 | 343.1 | 1.274 [1.270, 1.277] | no |

**The original overall build choice transferred.** Explicit O3 Borrowed
saved 93 ms clean and 92 ms per equivalent edit relative to Owned
release. It cost 15.7% more runtime than the fastest fixed alternative,
ordinary Borrowed. The latter improved the paired mean by 17.2% against
Owned release. The revised Owned-only choice failed the reserved target.
The original Owned release still qualified.

The aggregate hides costs. Against concurrent Owned release, explicit
O3 Borrowed was 14.0% slower on scans, 5.9% faster on distinct reports
and 7.3% faster on mixed reports. By caller the ratios were 0.984 Early,
0.821 Required and **1.063 Audit**. At width 2689 for audited mixed input,
query time alone was 60 vs 39 µs. The [linked locations](data/locations.csv)
put the first vector add at offset 55 vs 7 modulo 64, consistent with
09.2's controlled result. This does not establish a cause for every loss.
A per-caller latency target would require a separate decision.

### Evidence and repair

| Earlier work | Outcome on the new producer |
|---|---|
| Lean proofs | All seven imported or local module files and the oracle executable retained identical hashes and modification times in the same Lake project. No proof edit. The obligation to reconstruct the ordered bytes remains at the receiver boundary. |
| Rust interface | The original decoder still handles a resident slice. A new feature-gated receive method and caller-owned storage supply a sufficiently long loan. Owned needed an incremental bucket builder. The two update algorithms and the borrowed word iterator survived unchanged. |
| Executable checks | The old corpus and oracle ran unchanged. The adapter needed a receiver and a different call site. Five new vectors and the deliberately late copy exercised the boundary. Reordering checks, acceptance and cells are all still needed. |
| Performance | The decoder still avoids native ID vectors. The old density-independent allocation prediction no longer applies to the whole service. Receipt volume, first delivery size, allocator and placement materially affect costs. |
| Decisions | Both overall choices transferred, one for build time and one for execution. The near-boundary revision for Owned failed. Report the objective alongside each recommendation. |
| Compilation artefacts | The [transition log](data/replay.json) shows two rustc invocations for each observer build. The library changed from one native archive member to two with different hashes. The observer and service were rebuilt with different hashes. In contrast, the B explicit O3 fold edit rebuilt both units but produced identical linked bytes for each single-variant build. |

During the transition the cached Lake check took 137 ms, the Rust
observer rebuild 526 ms, Lean execution 174 ms and Rust observation
185 ms. The recorded 50 ms comparison excludes JSON parsing of the full
output and the separate 136 service regressions. These single observations
measure rerun work. We did not time author effort or measure a counterfactual
rewrite. The repair included factoring the bucket builder, implementing
the receiver, adapting the observer, adding refill tests and changing
the allocation check. There was no new proof library or Cargo dependency.

The [original structural checks](data/b-signals.csv) still distinguish
vectorised profiles. Release Borrowed's decoder retained the simple
memcpy shape. The new receive method contains additional calls, so that
local signal cannot certify the cost of the producer. The probe showed
identical allocation counts, bytes and peaks across profiles for each
of 36 fixed delivery/implementation combinations. Compare like deliveries,
then perturb the split, instead of expecting constant bytes across wire
volumes. Missing or moved code still requires inspection.

**Recommendation.** Retain the ordered wire and atomic-update checks,
a small set of contrasting delivery splits, the build/edit target test
and the two scoped code signals. For future comparisons include a
placement control before attributing speed to a source change. Measure
the production distribution of first-delivery sizes and audit obligations
before adopting a single policy. These results cover one compiler, CPU,
allocator and workload family. They do not justify a general selector.

### Reproduce the final score

Use this experiment's revision for the B sources and scripts. Run the
earlier build and measurement commands in order. Then run
`python3 study.py fresh` followed by `python3 score.py --linked`.
To verify only the saved results run `python3 score.py`. It checks
12,096 paired-study batches against the independent Python oracle,
the conformance of measured binary hashes across stages and the
recorded reuse of Lean artefacts. It also checks the 140 placement batches.
