# Experiment 06 — Matched Lean and Rust activity grid

The [fresh evaluation](#fresh-evaluation-065) supports a
plain owned vector as the starting point. Compact schedules and checkpoint
format mattered. Native load instructions alone explained little about
the cost of a complete stream. See [reproduction](#reproduction).

## 06.1 — Pin behaviour before comparing implementations

Can a different service reproduce the grid's outputs on the wire, including
inputs outside the old timing generator? We expected the old digest checks
to survive, but needed an explicit empty scan and independent decoding.

Run `python3 corpus.py` here and `python3 ../05-activity-grid/verify.py`
for the archived batch regression. [Cases](cases.jsonl) contain width,
query count, starting column, caller and hex packets. Integers are exact
unsigned values. Parse them without a floating-point intermediate.
The expected triple contains six steps, saved grids and the digest.
Each step contains acceptance, the old sample, all row-major cells, row
sums and rectangle sums, in that order. The two audit grids precede
intervals 0 and 2. See [commitments](NOTES.md) for domains and fresh cases.

[Python](../05-activity-grid/verify.py) now decodes bytes and increments a
set of active positions, including an explicit empty set for stride zero.
The [check](Check.lean.in) takes Experiment 05's boxed reference body,
substitutes the original logical ID lists for schedule generation and
separately checks the Lean wire decoder against those lists. [Generation](corpus.py)
uses seven fixed streams and ten seeded fragment interleavings, including
retransmissions, invalid suffixes and a maximum UInt32 ID.

All 102 interval traces agreed, including saturation and wraparound.
All 22,400 prior batch checksums still pass. Python rejected six malformed
framing cases outside Lean's trusted framing domain. This establishes a
common executable check. It gives no proof about the decoder or future
ports. Reuse these cases before timing either Rust service.

## 06.2 — Does the Rust reduction leave an opportunity?

Run `python3 builds.py reduction`, `cargo test --release --locked` and
`python3 reductions.py`. Use `--analyse` on the latter for stored samples.
The [Rust library](src/reduction.rs) has no native dependencies. The
[ABI wrappers](abi.rs) belong to the [separate driver](harness.c).
We compiled [the old C kernels](../04-efficient-primitives/reduce.c)
with leanc O3 and the Rust wrappers with rustc O3, one codegen unit and
panic abort. GCC linked both with a generated placement script and no LTO.
See [host](data/machine.txt), [linked addresses and hashes](data/placement.csv),
[batches](data/reductions.csv) and [ratios](data/reduction-summary.csv).
Assembly and abi.ll are under `../../.lake/rust06`.

The driver starts from a 64-byte boundary, shifts by 0, 8 or 1 byte and
writes identical values at equal row pitch. Offset 1 uses only byte paths.
Only offset 0 qualifies for aligned C. Inputs range from 31 to 1,048,576
words. We fill roughly 512 KiB of rows or one larger row and check each
before timing one or eight reductions per row. Each measured call includes
one indirect call and result accumulation. Packet preparation is excluded.
The byte API rejects partial words. The timed wrapper takes whole word
counts, so the compiler can remove the remainder check. The negative
control calls the identical general C entry under another label.

| 4095 words, eight reads, offset 0 | General C ns | Aligned C ns | Rust words ns | Rust bytes ns |
| --- | ---: | ---: | ---: | ---: |
| Vector loop 48 bytes into block | 420.9 | 420.8 | 420.9 | 420.9 |
| Vector loop 16 bytes into block | 217.8 | 217.0 | 218.5 | 218.1 |

Both Rust loops and general C use movdqu and paddq with a scalar tail,
109 bytes each, with no calls or per-word bounds failure path. Aligned
C uses memory operands and 101 bytes. Across the 24 typed and 36 byte
contrasts against general C, 16 and 27 respectively fell wholly inside
the 5% band. The rest were unresolved. Only two short aligned C cases
were materially slower. No consistent Rust-specific gap justified explicit
SIMD. Moving the same instruction sequence again changed time substantially.

[Cargo trials](data/reduction-cargo.csv) took 69 ms clean, 12 ms cached
and 35 ms after replacing copied/fold with an equivalent closure. These
are medians of five temporary release builds, with opt-level 3, no incremental
cache and stable dependencies. The runner retains verbose logs in scratch.

**Verification feasibility.** [Tool output](data/feasibility.txt) records
that Miri was unavailable on pinned Rust 1.99.1 and cargo-kani was absent.
`cargo +nightly miri test --locked --offline` passed the wrapping, partial
word and [valid raw pointer tests](tests/abi.rs) on the installed nightly.
This is dynamic evidence on a different compiler. Experiment 08 could
relate the safe fold to the Lean wrapping row sum. Memory validity, length,
alignment and the actual compiled boundary remain separate obligations.

## 06.3 — Algorithmically matched service

How much changes with the same update and ownership decisions? At this
commit run `python3 builds.py matched`, `python3 bench.py matched` and
`python3 allocator.py`. [The driver](bench.py) builds the final Lean service
in a private Lake project, checks it against its boxed specification and
calls [Rust](src/main.rs) on the corresponding bytes from Python. Input
packet creation and hex transport precede timing. Both decode inside.
[All 34 Rust traces](data/matched-traces.csv) passed, including both sources.

[Matched](src/matched.rs) uses tight contiguous words. A single-threaded Rc
retains each required original. make_mut runs once before a nonempty set
of writes. Scans increment current cells. External reports validate bounds
then read all increments from one retained original. The [loop](src/lib.rs)
matches the early sample, delayed sample and retained audits. Untimed
traces record backing pointer changes. A scheduled audited stream shows
two replacements, a required dense scan six, an empty scan zero.
The reference counter is separate from the vector. Lean's packed control
rechecks exclusivity inside write_word-style native accesses on each write.
Rust uses direct slices and its own allocator. The two reduction
implementations also have distinct linked addresses.

For conversion only, Rust produces one Box per checkpoint cell then
copies into a contiguous vector. Lean constructs a pointer array with
boxed UInt64s and packs it. These have the same stages but different
headers and allocators. The next comparison removes this artificial
input format from ordinary Rust.

We took the union of Experiment 05 development and previously published
evaluation cases, deduplicated by shape, caller, report mode and source.
There are 192 cases. Within each shuffled round both services run in
random order on each case, with three warmups and four or twelve streams
per batch. Each digest is checked against Python. Raw times are batch ns.
Group costs are equal-weight means of per-case medians. Intervals use
paired round means. Caller groups contain different shapes. Compare
implementations within each row.

| Direct producer | Lean µs | Matched Rust µs | Rust / Lean |
| --- | ---: | ---: | ---: |
| Scheduled early | 279 | 64 | 0.228 [0.226, 0.232] |
| Scheduled required | 329 | 141 | 0.426 [0.424, 0.432] |
| Scheduled audit | 287 | 74 | 0.259 [0.256, 0.266] |
| External early | 384 | 222 | 0.579 [0.571, 0.586] |
| External required | 507 | 281 | 0.556 [0.546, 0.570] |
| External audit | 227 | 198 | 0.875 [0.868, 0.884] |

Scheduled early setup fell from 90 to 13 µs and update from 152 to
20 µs. The linked Rust loop has make_mut outside the traversal and
conditional moves for saturation. Its row reduction uses movdqu/paddq.
With **boxed conversion** all six rankings reversed. Rust/Lean ranged
from 1.064 to 1.762. For external audit Rust setup alone took 478 µs.
Use these costs for this input contract only.

One surprising cost was final release. In a [same-binary control](allocator.py)
we varied only the glibc mmap threshold setting. At width 4095, stride 16,
eight queries and required originals, setting MALLOC_MMAP_THRESHOLD_ to
2 MiB cut release from 18.3 to 12.6 µs but increased total from 266 to
357 µs. Early was within 2%. [Raw data](data/threshold.csv) and
[contrasts](data/threshold-summary.csv) establish allocator sensitivity.
We kept defaults and have no direct evidence of a particular syscall.

[Samples](data/matched.csv), [case phases](data/matched-cells.csv),
[mixes](data/matched-mix.csv), [CPU](data/matched-cpu.csv),
[binaries](data/matched-binaries.csv) and [Lean builds](data/matched-lean-build.csv).
[Cargo](data/matched-cargo.csv) took 413 ms clean, 12 ms unchanged and
380 ms for the equivalent reduction edit. This includes linking the CLI.

## 06.4 — How much does ordinary Rust already provide?

[Owned](src/idiomatic.rs) takes a Vec directly, clones it for an explicitly
requested old grid, and handles external packets by checking bounds then
incrementing only the first occurrence of each ID. The seen array is a
byte per cell per accepted nonempty interval. This algorithm enforces
once-only updates directly. Experiment 05's validator instead used a
bitmap to decide whether to fall back to snapshot.

Two [controls](src/matched.rs) separate changes. **Native** keeps Rc and
snapshot but accepts an owned vector checkpoint. **Seen** also switches
to first-occurrence updates while keeping Rc. Moving from Seen to Owned
changes which grid is copied. Required Owned clones the old state before
every report, including rejected and empty intervals. Rc shares the old
state and copies the destination only on a write. All Rust choices share
the same decoder and consumers and are selected before the timed loop.

Run `python3 builds.py idiomatic`, `python3 bench.py idiomatic`,
`python3 allocations.py` and `python3 ownership.py`. Rebuilding with all
variants moved the Rust row loop from 0x1b930 to 0x23cc0. Use the new
within-build comparisons. [Traces](data/idiomatic-traces.csv) passed all
136 cases. Pointer changes count replacements of the working vector.
An eager clone of an archive leaves this pointer unchanged.

| Development stream µs | Lean | Matched | Native | Seen | Owned |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct early scan | 279 | 68 | 68 | 68 | 68 |
| Direct required scan | 329 | 145 | 145 | 145 | 97 |
| Direct audited scan | 288 | 79 | 79 | 79 | 79 |
| Direct early external | 384 | 222 | 224 | 159 | 153 |
| Direct required external | 503 | 276 | 278 | 277 | 278 |
| Direct audited external | 226 | 203 | 202 | 166 | 162 |
| Checkpoint early scan | 380 | 455 | 68 | 68 | 68 |

The last row changes the producer contract at Native. All variants still
produce the input inside timing. Native takes ownership of an already
compatible vector. At width 4095, stride 16, eight queries, this took
14 allocation requests versus 32,775 for the boxed checkpoint.
On direct early external, Seen/Native was 0.713 [0.701, 0.722].
With a required original it was 1.001 [0.994, 1.013]. At the same shape
for mixed reports, early peak requested live bytes fell from 606,216 to
376,856. Required peak instead rose to 638,976 with Seen.

[Allocation measurements](data/allocations.csv) use a separate
[counting allocator](counters.rs) around one ordinary service invocation,
including deallocation. Reallocations count their new size. These are
requested bytes, excluding the wire, allocator metadata and system page
effects. The [probe](allocations.py) checks zero remaining tracked bytes
and the digest. It supplies no timing data.

**The ownership ranking depends on the allocator.** The two required
scan implementations requested about 1.84 MB each at that shape. A
[paired control](data/ownership.csv) in the same binary gave the following
[Owned/Seen totals](data/ownership-summary.csv).

| glibc setting | Ratio | Interval |
| --- | ---: | ---: |
| Default | 0.608 | 0.595–0.626 |
| mmap threshold 2 MiB | 1.174 | 1.156–1.251 |
| trim threshold 2 MiB | 0.988 | 0.967–0.999 |

This rules out a general claim that eager cloning is faster here.
Keep defaults for the reserved cases. The owned vector remains the
simplest starting point.

[Samples](data/idiomatic.csv), [phases](data/idiomatic-cells.csv),
[mixes](data/idiomatic-mix.csv), [pairs](data/idiomatic-pairs.csv),
[host load](data/idiomatic-cpu.csv), [identities](data/idiomatic-binaries.csv)
and [builds](data/idiomatic-cargo.csv). The four-variant executable took
670 ms clean, 12 ms cached and 631 ms after the reduction edit. It includes
all controls, so this is not an isolated cost for Owned.

## Fresh evaluation (06.5)

We froze the [inputs and choice](NOTES.md) before opening the reserved
cases. The final [Rust and Lean executables](data/fresh-binaries.csv)
have the same hashes as in 06.4. We crossed the three reserved triples
with both starting columns, producers, sources and early/audit obligations.
Each table row below gives six direct-production cases equal weight.

| Six-interval stream | Packed Lean µs | Matched Rust µs | Owned Rust µs | Owned / Lean |
| --- | ---: | ---: | ---: | ---: |
| Early scheduled | 406 | 101 | 101 | 0.246 [0.243, 0.256] |
| Audited scheduled | 426 | 112 | 111 | 0.264 [0.259, 0.267] |
| Early mixed external | 616 | 398 | 317 | 0.515 [0.509, 0.522] |
| Audited mixed external | 622 | 526 | 453 | 0.726 [0.718, 0.738] |

**Keep Owned as the Rust baseline.** Among the three Rust policies
with the same input contract, it ranked first in six of eight [mixes](data/scores.csv).
Native won the two early scheduled comparisons by 27 ns direct and 107 ns
with an owned checkpoint. Both paired intervals were inside the practical
band. This is a ranking of measured means, with near ties. The checkpoint
score compares only Rust policies that take the same native input.
The raw tables also retain the historical boxed conversion path for
context. Its ratios to an owned Rust checkpoint include a format change.

[Raw batches](data/fresh.csv), [cells](data/fresh-cells.csv),
[phase means](data/fresh-mix.csv), [paired contrasts](data/fresh-pairs.csv),
[traces](data/fresh-traces.csv), [CPU](data/fresh-cpu.csv) and
[Lean compilation](data/fresh-lean-build.csv). The [validator](validate.py)
checked 22,176 timed service batches across 06.3–06.5 against the Python
oracle, including phase bounds, complete rounds and workloads.

### Transfer and remaining opportunities

1. **Producer structure matters.** Compare [the same active cells](data/schedules.csv)
   delivered as scheduled ranges or distinct external IDs. At width 4095,
   early direct Owned took 108 vs 767 µs at stride 1 and 42 vs 52 µs at
   stride 16. This combines wire volume, decoding, validation and update
   differences. Keep a compact range when the producer really has one.
   It would be incorrect to assume structure for arbitrary reports.
2. **External decoding merits the first follow-up.** Fresh Owned early
   setup including decode took 189 µs out of 317, versus 19 µs setup on
   matched-shape scheduled input. Test whether a producer that supplies
   contiguous validated fragments can avoid materialising all the IDs.
   A 25% cut in the 170 µs setup difference would save about 43 µs per
   stream, or 13% early and 9% audited. This is a sensitivity estimate.
   Preserve atomic rejection, delayed fragments and retransmissions.
3. **Ownership remains workload-dependent.** In the fresh direct runs,
   switching from snapshot to first occurrences under Rc saved about
   18% early and 11% audited. Changing from that Rc implementation to
   Owned gave paired ratios 0.961 and 0.962. The latter interval crossed
   the practical margin. Audit raised the Owned external update phase
   from 42 to 157 µs. A quarter off the latter phase would save 39 µs,
   about 9% overall. Test archive lifetime and allocation reuse separately,
   with allocator controls, before retaining another implementation.
4. **No immediate SIMD or padding project.** Safe Rust already generated
   vector reductions. Fresh Owned query time was about 45 µs in all four
   direct groups. Code placement affected the isolated reductions. The
   service used tight rows throughout, so benefits of an alternative
   padded Rust producer remain unknown. A faster timed kernel alone does
   not justify changing the representation.

### Compilation and verification boundary

[Build runner](builds.py), medians of five trials using the same
release commands and algebraically equivalent fold edit. Times are
milliseconds including Cargo startup. Clean uses a fresh private target,
cached changes nothing and edit changes the reduction source with the
rest cached. The project has no third-party dependencies. Default Cargo
release used opt-level 3, no explicit LTO, CPU feature or incremental
overrides. Raw files include CPU time and peak RSS.

| Build scope | Clean | Cached | Edit |
| --- | ---: | ---: | ---: |
| [Reduction library](data/reduction-cargo.csv) | 69 | 12 | 35 |
| [Matched service](data/matched-cargo.csv) | 413 | 12 | 380 |
| [Owned service alone](data/owned-only-cargo.csv) | 398 | 12 | 364 |
| [All Rust controls](data/idiomatic-cargo.csv) | 670 | 12 | 631 |

The Owned-only measurement removes the control modules and their CLI
arms in a private copy. The four-variant application has a real edit cost.
This does not establish the cheapest compiler settings meeting an ordinary
release latency target. Keep that comparison for Experiment 09.

The reusable Lean evidence covers schedules, saturated updates, offsets
and archived histories. Full traces and Miri checks increase confidence
in the port. No proof connects Rust source or either backend to those
theorems. The wrapping fold and little-endian byte decoding are small
candidates for a future correspondence check. The installed Miri required
nightly. Any proof tool would need its own compatibility check.

**Review point.** Prioritise the external producer and archive experiments
only if their end-to-end opportunities justify the work. Retain the
existing shared corpus and simple Cargo project. The [Experiment 07 study](../07-rust-selection/report.md) now covers
both priorities.

## Reproduction

From this directory use ordinary `cargo test --locked --release`. The
service accepts one hex packet per line on standard input. For an audited
scan, this example prints six step records, the archived grids and digest.
The diagnostic pointer count goes to standard error.

```sh
printf '01\n01\n01\n01\n01\n01\n' | cargo run --quiet --release -- idiomatic direct audit 7 2 1 test
```

The CLI arguments are variant, source, caller, width, queries, left column
and either test or a repetition count. With a count it prints batch ns
for total, setup, update, report, query, archive and release, then the
digest. The complete standalone Rust project needs no Lean installation.

For the experiment scripts use Python 3, Lean from the repository pin,
the pinned stable Rust toolchain, GCC and GNU binutils on Linux x86-64.
The timing runner pins a CPU via scripts/build.py. BENCH_CPU overrides it.
Inspect linked assembly in `../../.lake/rust06`. Run the following to
check the saved results without rerunning timing.

```sh
python3 corpus.py
python3 ../05-activity-grid/verify.py
python3 reductions.py --analyse
python3 bench.py matched --analyse
python3 bench.py idiomatic --analyse
python3 bench.py fresh --analyse
python3 validate.py
```

Benchmark commands replace the corresponding data. Use commit 121741b
for the original reduction build and feasibility test, b5aa537 for
matched-only measurements and 987250d for the four-variant measurements.
Run `python3 builds.py owned-only` and `python3 bench.py fresh` on the
06.5 tree at c28d3d4. Use separate worktrees to retain historical versions.
