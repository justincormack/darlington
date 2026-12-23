# Experiment 10 — Reconstructing compiler optimisations in Rust

[Plan](../../experiment-10-rust-compiler-optimisations.md) at b998f40.
The [decisions](NOTES.md) distinguish predictions from discoveries.
All commands here run in this directory, sequentially, with the pinned
toolchains and repository history. Private sources and dumps go in
`../../.lake/rust10/<variant>-<profile>/`.

**Main finding.** Readable Rust expressed the consequential decisions
examined here. On the [reserved mix](#reserved-evaluation), separate
fragment loops, a common bounds check and a stride-one path together
saved 9–18% across explicit O3 placements and 2–9% in ordinary release.
Individual cases lost up to 27%. The [case summary](#what-the-evidence-supports)
records which changes are worth keeping.

## 10.1 — Establish what the compiler did

**Aim.** Test the predictions from 09 on the recycled receiver and find
decisions we can isolate. Use the single Borrowed service from 09 B
at b621d33 with fresh snapshots, default allocator and one stream.
[Environment and rustc commands](data/environment.txt) record rustc
1.99.1, LLVM 23.1.1, default x86-64 target on a Ryzen 7 255 and CPU 4.
Use release settings with LTO off and 16 codegen units across the five
levels. Ordinary release keeps Cargo's defaults. `novec` changes only
loop vectorisation relative to explicit O3.

Rebuild with `python3 matrix.py` and `python3 signs.py ref`. The
[build record](data/ref-build.csv) hashes the ordered source filenames
and contents, normal executable, extra-emission executable, combined
LLVM IR and MIR. Text is ELF .text bytes. Each normal binary must
match the 17 complete direct service traces. [Signals](data/ref-signals.csv)
use normal linked addresses and sizes, static instruction sites and
same-named IR definitions where available. Missing matches require
inspection. Calls exclude tail jumps. Count neither sites nor helper
symbols as dynamic operations.

**Results.** In grid.mir, find `fn sum_words`, Borrowed's `apply` and
`fn scan`. O3 still has the fold, positions, cloned validation and
generic once. In grid.ll search for the demangled function comments.
The rectangle input is readonly, noalias and aligned to eight bytes.
The vector body loads two pairs with that alignment and adds without
no-wrap flags. At O3 the corresponding linked loop in asm is

```asm
1e470  movdqu -0x10(%r10,%rsi,8),%xmm2
1e477  paddq  %xmm2,%xmm1
1e47b  movdqu (%r10,%rsi,8),%xmm2
1e481  paddq  %xmm2,%xmm0
1e48e  paddq  %xmm1,%xmm0       # combine accumulators after loop
1e492  pshufd $0xee,%xmm0,%xmm1
1e497  paddq  %xmm0,%xmm1       # combine lanes
1e4b0  add    (%rdx,%rdi,8),%rsi # scalar tail
```

| Profile | Rectangle bytes | paddq | Scan bytes | Borrowed apply bytes |
|---|---:|---:|---:|---:|
| O0 | 680 | 0 | 369 | 370 |
| O1 | 483 | 0 | 252 | 187 |
| O2 | 675 | 4 | 275 | 190 |
| O3 | 1125 | 4 | 275 | 190 |
| Os | 495 | 0 | 153 | 182 |
| O3 novec | 1117 | 0 | 275 | 190 |
| Ordinary release | 1125 | 4 | in apply | 486 |

O0 calls a separate sum_words. At O2 and O3 the rectangle IR has a
vector reduction. Disabling loop vectorisation removes both the IR
reduction and linked packed adds. [O3 remarks](data/remarks-3.txt)
from a separate build with line information report width two and
interleave two in slice iteration. [Os](data/remarks-s.txt) explicitly
declines implicit vectorisation.

At O3 validation uses Chain try_fold and a closure helper. The update
in once tests fragment state at 1f630, loads an ID at 1f664, checks
the marks bound at 1f66d and checks the cell bound on first visit at
1f684. Its IR has one alignment-one i32 load and one shared bounds failure
site. Ordinary release inlines validation and scan into apply but
still calls once at 1c951. Extra emission changed only the ordinary
release hash. In particular the emitted IR puts the update in apply,
so its counts cannot describe the normal executable.

**Conclusion.** Reconstruct the two-pair reduction first. Try to
preserve the fragment-specific validation loops through the update,
where the compiler still handles transitions per ID. Eliminating the
remaining checks and specialising the scan are new hypotheses. The
O3 scan peels an iteration and uses scalar uadd.sat with no stride-one
path. Its loop trip count defeated vectorisation in the remarks.

## 10.2 — Wrapping reductions

**Aim.** Test whether source can carry the parallel reduction independently
of LLVM loop vectorisation. [Scalar](scalar.rs) changes syntax only.
[Lanes](lanes.rs) partitions into fours. [Pairs](pairs.rs) expresses two
SSE2 sums under the same x86-64 baseline. Its compile guard and four-word
chunks establish the feature and extent of each unaligned access. The
two-word output is fully initialised. No cross-group pointer arithmetic
or extra alignment is required.

[Lean](Lanes.lean) proves the four-lane recurrence for arbitrary initial
accumulators, groups and tail by UInt64 associativity and commutativity
(`lean Lanes.lean`, propext only). The Rust partition and intrinsic semantics
are outside that theorem. [Tests](data/sum-tests.csv) include all lengths
0–128 at eight offsets with overflowing sums checked against u128.

### Protocol for this and subsequent pieces

Run `python3 prepare.py sum`, `python3 prepare.py pair`,
`python3 evidence.py sum`, `python3 measure.py sum`,
`python3 layout.py sum` and `python3 isolated.py` sequentially.
[Preparation](prepare.py) lists profiles per variant. Use the same commands
with the indicated stage in later sections. The [test runner](evidence.py)
uses a separate all-service release crate per source, the grid tests,
136 full traces and the 09 recycled replay of 7,505 batches against the
executable Lean model. It checks the 08 diagnostic exceptions separately.
The normal single-service builds also check full traces directly.

[Measurement](measure.py) retains 14 shuffled paired rounds with three
warm-ups per process and 12 measured streams below width 1500, four
otherwise. Check every batch digest against the independent Python model.
Raw phase times are summed ns. Tables use means of case medians in µs
over the last nine rounds. Ratios are medians of paired round means with
second and eighth ordered values in the CSVs. These describe variability.
Append `--analyse` to measurement or [layout](layout.py) commands to
recheck stored batches. Layout uses four linker note lengths with
normalised disassembly checks. The entire binary moves, so even an
unchanged query can accompany a different update time.

**Results.** [Signals](data/sum-signals.csv) and the [second control](data/pair-signals.csv)
show why a single pass switch can mislead. Count linked rectangle paddq
sites, including finishing and unrolled operations.

| Source | O1 | O3 | O3 loop vectoriser off | Both loop and SLP off | O3 rectangle bytes | O3 query µs | O3 stream µs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fold | 0 | 4 | 0 | 0 | 1125 | 71.0 | 125.6 |
| Scalar | 0 | 4 | 0 | — | 1151 | 71.1 | 121.4 |
| Lanes | 0 | 44 | 40 | 0 | 2346 | 42.8 | 93.1 |
| Pairs | 12 | 28 | 24 | 24 | 2147 | 43.1 | 97.4 |

With loop vectorisation off, lanes still uses `add <4 x i64>` in IR.
Switching off SLP too removes the packed adds. Pairs retains them even
then. It controls the pair operation, while unrolling and tail handling
remain compiler decisions. Only four sites remain in pairs at Os.
At O1 pairs halved [stream time](data/sum-mix.csv) on this deliberately
query-heavy mix of three Early scans with eight queries. The original
fold recovered essentially the same packed operations as the scalar
loop at O3. Both depend on compiler recognition.

[Isolated](data/isolated.csv) O3 medians at 2,304 offset words were
175, 175, 158 and 151 ns respectively. The artificial boundary produced
[22 and 14 sites](data/isolated-code.csv) in lanes and pairs, half the
in-context counts. In the [placement control](data/sum-layout-mix.csv),
the fold query took 45 µs at three addresses and 71 at one with
[unchanged instructions](data/sum-layout-sites.csv). Lanes stayed near
43. Its stream ratio ranged from 0.740 to 1.007. The apparent large
O3 win depends heavily on placement.

**Conclusion.** Keep the readable fold by default. Carry lanes forward
as a robustness check because the query time was consistent, despite
2,160 extra linked text bytes at O3. Pairs buys control at lower levels
at the cost of unsafe, target-specific source. No measured O3 benefit
over safe lanes justifies retaining it. A pass-disabled build is a
diagnostic only. Time the useful profiles and use O0, O2 and Os mainly
to identify changes of structure.

## 10.3 — Traversing two fragments

**Aim.** Carry the fragment-by-fragment shape seen in validation into
the first-visit loop. [Visit](variants.py) keeps chained validation,
consuming a fresh iterator directly. [Split](split.rs) uses separate
loops for both passes, sharing each body. Both keep one allocation per
nonempty accepted interval and decode the same immutable words twice.

Run prepare, evidence, events and measure with argument `split`, then
layout with `split` and `release`. The [event check](events.py)
instruments validation IDs, consumed update IDs and completed cell
stores in a separate crate. It compares these with the Lean sequence,
the prefix through first failure and first occurrences on success.
[Results](data/split-events.csv) cover 39,019 accepted and 5,897 rejected
external intervals per version, including empty fragments. All three
passed. Swapping just the two update calls changed 916 interval traces.
Even that faulty version matched every decoded sequence, acceptance
and intermediate grid. The order check detects divergence from the
specified traversal even when the application result is invariant.

**Results.** At O3 the [linked functions](data/split-signals.csv)
change from apply, once and two validation helpers (706 bytes combined)
to a 576-byte apply with four alignment-one ID loads in IR. Its validation
comparisons at 1ea35 and 1ea64 lead to rejection. The two write sites
near 1eaf4 and 1eb94 have their own loop back edges. There is no
per-word fragment choice. O1, O2 and Os also have four load sites.
O0 retains helper calls. The separate visit control still has validation
helpers at explicit O3. This comparison includes changes to inlining
and iterator construction. It cannot price a single branch.

| Profile | Original update µs | Visit µs | Split µs | Split stream ratio | Range across four placements |
|---|---:|---:|---:|---:|---:|
| O1 | 326 | 212 | 147 | 0.730 | — |
| O3 | 256 | 200 | 146 | 0.791 | 0.788–0.860 |
| Ordinary release | 154 | 132 | 131 | 0.956 | 0.868–0.951 |

[Development streams](data/split-cells.csv) use Early at width 4095
with no queries. Include balanced dense and sparse distinct reports,
dense mixed reports and dense distinct with either delivery carrying
seven eighths. The [O3](data/split-layout-mix.csv) and
[release](data/release-layout-mix.csv) effects survived all four
placements in aggregate. Release already inlined validation. Splitting
that pass added little there.

**Conclusion.** Retain split for bounds and robustness tests. This
source directly expresses separate traversals and reduces dependence
on inlining across the chain. It also duplicates word decoding from
positions, so keep the consumption check. Repeated checks remain in
both update loops despite a single shared IR failure site.

## 10.4 — Communicating validated bounds

**Aim.** Isolate two facts. Marks and cells have equal lengths, and
every word has already passed validation. Run prepare, evidence, events,
measure and layout for `equal` first, then `bounds`, as in 10.3.

**Results.** [Equal](variants.py) reborrows marks as
`&mut seen[..cells.len()]`. At O3 the mark check now suffices for the
cell update. The first loop compares at 1e30e and the second at 1e37d.
In split the corresponding pairs were 1eb16/1eb2a and 1ebb5/1ebc5.
The relevant apply shrank from 576 to 503 bytes. Ordinary release
already used a single comparison per ID in both versions. Inspection
also caught a counting error. The initial script counted LLVM's comment
and the panic call itself. [Corrected counts](signs.py) throughout
this report count actual calls and invokes. A single shared panic can
serve four branches.

The [equal mix](data/equal-mix.csv) yielded an O3 stream ratio of 0.940
against split, but [placement](data/equal-layout-mix.csv) gave
0.907–1.030. Release was essentially unchanged. A private
[Interval](checked.rs) makes validation necessary for commit, but at
O3 the optimiser outlines new and commit. The former returns a descriptor
for the original three slices. No IDs are materialised and no extra
allocation is required. Commit still checks at 1fcdd and 1fd2d.
[Code counts](data/bounds-signals.csv) include the helpers. Together
with apply they use 626 bytes.

**Safety boundary.** The diagnostic assume variant adds one
`assert_unchecked` at the point of consumption. Only `new` constructs
the private value. It checks both slices before commit is reachable,
using the identical little-endian conversion and cast. The words are
shared immutable data, the grid borrow is exclusive, and commit takes
the value by move with no replacement inputs. Neither length can
change and the marks slice is formed at exactly that length. Both
visits close over those same slices. Reordering or replacing a decoder,
adding a constructor or allowing mutation requires a new review.
The [trace build](data/bounds-events.csv) additionally asserts each
assumption at runtime. The proof about model rejection from 08 and
these tests have distinct scopes. Neither proves Rust memory safety.

At O3 the assumption becomes llvm.assume in commit. Mark tests remain
but bounds branches disappear. LLVM now unrolls both loops by two with
odd prefixes, increasing commit from 373 to 532 bytes. This measures
the combined effect. [Update times](data/bounds-mix.csv) for equal,
checked and assume were 115, 117 and 107 µs at O3 and 132, 133 and
120 µs in release. Paired whole-stream ratios of assume to equal
were 1.019 at O1, 0.979 at O3 and 0.964 in release.

**Conclusion.** The [four placements](data/bounds-layout-mix.csv)
gave O3 stream ratios 0.966–0.997 and update ratios 0.905–0.943
for assume versus equal. Improving the kernel is possible. The
whole-stream saving is small even on this update-heavy mix. Keep
equal as a safe candidate for the edit test. Neither the maintenance
obligation of assume nor a general validated-index library looks
justified for this grid.

## 10.5 — Scheduled scans and code size

**Aim.** Test a new stride-one specialisation alongside a size decision
suggested by Os. Run prepare and evidence for `scan`, measure and layout
for both `scan` and `size`, then `python3 size.py`. Both source changes
are in [variants.py](variants.py).

**Dense.** Check step once and iterate each complete row directly for
one. The original fallback remains. The caller handles zero. This
preserves the same row order, final partial-row policy and saturating
increment. [Tests](data/scan-tests.csv) include changing strides, zero,
oversized strides and saturation.

At O3 scan starts with a guard at 1f76b. The contiguous body unrolls
by four and uses scalar inc/cmove. [Signals](data/scan-signals.csv)
show seven scalar saturating sites including the fallback and zero
vector saturating sites. Disabling loop vectorisation leaves the same
counts and 588-byte scan, up from 275. [Remarks](data/dense-remarks.txt)
include cost-model refusals in slice iteration and trip-count problems
in the fallback. The slice locations alone cannot uniquely identify
the loop. Whole linked text grows by 304 bytes.

At width 4095 [O3 update time](data/scan-cells.csv) fell from 70.9
to 35.5 µs for step one and from 33.0 to 21.0 for steps 0,1,4,1,255,2.
Across [placements](data/scan-layout-cells.csv) step-one update ratios
at widths 769 and 4095 were 0.408–0.503, with stream ratios 0.603–0.749.
At step four the update ranged from 0.925 to 1.083. Even the zero-step
stream ranged from 0.860 to 1.181. Treat the fallback cost as unresolved.
Retain the one guard and test its contribution to the full mix.

**Share.** At Os the rectangle and row helper call the same 30-byte
Copied::fold. At O3 both inline the reduction. Set `#[inline(never)]`
on sum_words to reconstruct sharing. The O3 rectangle drops from
1,125 to 728 bytes. Its four packed adds move into a single 125-byte
sum_words. A check limited to the rectangle would report a false loss.
[Named functions](data/size-functions.csv) including row helpers shrink
from 1,577 to 1,221 bytes. Whole text shrinks by 368 bytes to 279,235.
At Os an extra wrapper leaves whole text unchanged. Ordinary release
inlines row helpers elsewhere, so use its whole-text saving of 336 bytes.

The [O3 stream ratio](data/size-mix.csv) of 0.767 reversed under a
[placement change](data/size-layout-mix.csv), ranging from 0.766 to
1.372. The slow query moved from the original to the shared version
with unchanged instructions within each. The Os ratio was 1.002.

**Conclusion.** Ordinary source expresses a useful stride specialisation
without SIMD. The size decision is recoverable with a hint. Keep the
hint as an edit test for sharing. Its modest size benefit and volatile
timings give no reason to require that boundary in the application.

## 10.6 — Robustness and architectural conclusions

**Aim.** Test the cost of keeping source decisions through a revision.
Then score frozen versions on 27 reserved streams. The combined candidate
`joined` uses equal for external reports and dense for scheduled ones.
Both are safe. The existing message match selects the path. No new
selector or change to the wire, receiver, snapshots or archive contract
is required.

### Equivalent edit

The [revision](variants.py) changes all three iterator idioms in one
application edit. Fold references directly, including the tail of lanes.
Map copied words through the little-endian conversion. Use for_each
for the scheduled loops. Apply the same revision to the control and
each retained implementation. Interpret this as a robustness test.
Multiple changes and code placement preclude attribution to any
individual edit.

[Linked results](data/edit-signals.csv) illustrate the difference
between preserving a decision and freezing the generated implementation.
In explicit O3 the fold still has four rectangle paddq sites, lanes 44,
and share four in sum_words. Split and equal retain four ID load sites
and apply sizes of 576 and 503 bytes. The scan in the original shrinks
from 275 to 216 bytes but now calls a 144-byte StepBy::spec_fold at
1ff60. Joined has a 529-byte scan plus the same-sized helper, versus
588 bytes before. The guard remains. A test confined to scan would
have lost the fallback saturation operations. [Review checks](review.py)
therefore follow both possible reduction locations and examine the
out-of-line interval helpers.

### Cost of keeping the evidence

The investigation required one additional Lean lemma and its local
arithmetic helper, a disposable traversal observer and fault, and
separate builds for compiler diagnostics and executable comparisons.
The SLP control and the size study arose from inspection. The unplanned
counter repair and StepBy helper lookup were also discovery work.
No new parser, permanent assembly or compiler extension was required.
These are counts of artefacts and repairs. We did not independently
time human discovery or proof development.

For recurring checks, use Rust tests and the full service traces, plus
the observer when traversal changes. The Lean oracle and its definitions
carry over unchanged. Maintaining split requires keeping two conversion
sites in step with positions. Equal adds a single slice reborrow, dense
an eight-line branch, and share an attribute change. Lanes adds an
explicit partition, accumulation and tail. The interval constructor and
safety argument would need review on every change to traversal or
borrowing. Keep exhaustive profile and placement comparisons for new
claims about lowering or performance. They need no role in ordinary
Cargo builds.

[Emission cross-checks](data/emission.csv) compare all 19 ordinary
release builds with the separately emitted linked copies. Every release
hash changed. The once symbol disappeared in nine emitted copies
and the pairs rectangle had 28 packed adds instead of 27. All explicit
profiles matched their normal executables byte for byte. The table
compares symbol presence and instruction counts, which can expose a
difference but cannot certify equality.

[Edited tests](data/edit-tests.csv) and [consumption traces](data/edit-events.csv)
required no changes to the oracle or wire fixtures. A test-only import
was needed in the private interval module in 10.4. The revision itself
required adapting source matches in the tooling, including following
the new scan helper. No repair to the proposed algorithms was needed.

**Timing qualification.** A [pilot](data/pilot-edit-cpu.csv) overlapped
other activity on the host. Waiting for system-wide I/O pressure to
ease did not ensure an idle sibling. The [repeat](data/edit-cpu.csv)
after two minutes was also contended, with CPU 12 busy for 96% of its
ticks. The [paired comparisons](data/edit-paired.csv) include very
wide bands. Joined versus the original gave 0.792 at O3 before the
revision and 0.573 against the edited control afterwards. The latter
is not a credible estimate of the value of editing. Use the structural
and correctness results here. Retain both timing series for diagnosis.

Reproduce with prepare, evidence, events, measure and review for
`edit`, then `python3 emission.py`. The first timing series is archived
under `pilot-edit`. The frozen predictions and setup for the next step
are in [NOTES.md](NOTES.md#frozen-evaluation).

After the frozen evaluation, [one further replay](data/repeat-paired.csv)
of the edit mix had [CPU 12 idle for 818 of 823 ticks](data/repeat-cpu.csv).
Joined versus the matched original gave O3 ratios of 0.769 before
and 0.678 after the edit, and release ratios of 0.932 and 0.830.
The O3 dense distinct update changed from 349 to 427 µs in the
original and from 185 to 163 in joined. The source decisions survived
this edit, but the relative timings moved substantially. No version
was selected using this replay.

### Reserved evaluation

The [freeze](NOTES.md#frozen-evaluation) at b9a1422 predates opening
the 27 cases. Each of three reserved shapes crosses three callers and
three traffic modes. Report the ratio of each complete service to the
original in the same profile. Times in µs and paired ratios use the
[10.2 protocol](#protocol-for-this-and-subsequent-pieces).
CPU 12 was idle for 97.3% of [the main series](data/fresh-cpu.csv)
and more than 99% of both placement series.

| Source | O3 µs | O3 ratio | Release µs | Release ratio | Slower cases O3 / release |
|---|---:|---:|---:|---:|---:|
| Original | 288.6 | 1.000 | 248.5 | 1.000 | — |
| Lanes | 261.0 | 0.903 | 237.1 | 0.951 | 0 / 3 |
| Split | 251.6 | 0.874 | 228.5 | 0.920 | 3 / 0 |
| Equal | 241.4 | 0.841 | 228.0 | 0.918 | 0 / 0 |
| Dense | 264.3 | 0.918 | 238.8 | 0.960 | 0 / 8 |
| Joined | 237.1 | 0.826 | 243.7 | 0.979 | 0 / 9 |

[All results](data/fresh-mix.csv) and [per-case ratios](data/fresh-cells.csv)
include descriptive bands. Joined gave 0.816–0.832 at explicit O3
and 0.966–0.992 in release. The worst of its nine ordinary release
[losses](data/fresh-losses.csv) was 1.8% for Early scheduled traffic
at width 6655. No main-series case lost over 5%.

**Placement changes the judgement.** The four [explicit O3 controls](data/fresh-layout-mix.csv)
gave aggregate ratios of 0.863, 0.818, 0.881 and 0.912. [Ordinary release](data/ordinary-layout-mix.csv)
gave 0.962, 0.976, 0.905 and 0.955. This supports a greater than 5%
aggregate saving for joined at explicit O3. Ordinary release benefited
less consistently. Both versions used identical instructions across
their own four placements in the inspected regions after normalising
addresses. The O3 and release text increases for joined were 80 and
320 bytes respectively.

There were nine [O3 case and placement combinations](data/fresh-layout-cells.csv)
with losses over 5%, eight at the longest note. The worst was 26.9%
for Early scan at width 3329. Its query time grew by 58% despite an
update improvement of 5%. Two [release cases](data/ordinary-layout-cells.csv)
lost over 5%, also at the longest note, both scheduled at width 3329.
These reversals rule out a per-case guarantee.

**Which decisions mattered?** The [phase breakdown](data/breakdown.csv)
includes snapshots in the update cost. Across placements joined's
external update ratios were 0.703–0.748 at explicit O3 and 0.842–0.942
in release. Split alone captured much of the O3 improvement. Scheduled
step-one ratios were 0.487–0.569 and 0.501–0.553 respectively. Larger
strides ranged on both sides of parity. In the main mix adding dense to
equal gave total ratios 0.979 at explicit O3 and 1.071 in release.
The release query alone went from 26.6 to 41.6 µs despite unchanged
query source. Treat the apparent wins of lanes and the apparent costs
of the guard with the same caution. The controls do not support a
stable ranking of all six sources.

### What the evidence supports

| Compiler decision or new hypothesis | Simplest useful expression | Lowering and remaining difference | Evidence and confidence | Cost and disposition |
|---|---|---|---|---|
| Packed wrapping reduction | Natural fold or scalar loop | Recognition and profile dependent. O3 recovers two pairs | High for this target, pass control and sum tests | Four sites and 1,125 bytes in the original rectangle. Keep the fold |
| Independent lanes | Explicit chunking | SLP dependent at O3 without loop vectorisation. Different unrolling | High for structure, scoped Lean proof and tails. Moderate for timing | Larger code and steadier heavy queries. Keep as an alternative |
| Two packed sums | Primitive-assisted SSE2 | Survives both disabled passes. Unrolling still varies | High for control, manual safety argument and tests | Useful O1 control. Retire target-specific code |
| Ordered fragments | Explicit split traversal | Stable separate loops in the optimised edit. Helpers vary | High for consumption on tested inputs, swap caught | One shared body, duplicated conversions. Keep the observer |
| Common slice length | Explicit reborrow | Profile dependent. Release already merged checks | High for checks, low for stream effect | One line. Safe to carry with split |
| Previously validated IDs | Private checked value, primitive-assisted assumption for elimination | Safe value leaves a comparison. Assumption removes it and changes unrolling | High for O3 structure, manual invariant and event checks | Small stream gain. Retire unsafe variant |
| Contiguous scheduled case | Explicit guard | Stable specialisation in tested edits, scalar saturation | High at step one, unresolved fallback cost | Adds code. Keep for workloads with enough contiguous scans |
| Shared reduction | Explicit no-inline hint | Sharing survived the edit. Exact boundary depends on compiler | High for linked size, low for timing | 368 text bytes saved at O3. Optional size choice |

No examined case meets the criterion for inadequate source expression.
The strongest limitation is communicating an invariant about a second
pass over immutable data. A private Rust value keeps the validated
inputs together but conveys little to this optimiser. A narrowly scoped
assumption closes that gap at a maintenance cost. The measurements give
little support for generalising it into a library. The existing SSE2
intrinsics already supply the other missing control.

Inspection was most useful when it changed the experiment. It exposed
the separate SLP dependency, the Os sharing opportunity, the second
bound even after validation, and the caller-dependent location of
checks. A matching opcode count neither explains a pass nor guarantees
a fast loop. None of these results warrants storing derived LLVM IR
or assembly as a maintained implementation. Keep the source, tests,
limited checks and reproducible evidence. This judgement covers one
toolchain, processor and application family.

**Next comparison.** Carry the safe split traversal and its observer
into the next receiver change. Test the stride guard only with a stated
frequency of step-one scans. Include a link placement control before
ranking source variants, and record sibling activity from the first
pilot. The source alternatives remain in the experiment directory.
The reference grid is unchanged.

### Reproduce and check

Run the commands in each section from this experiment's directory.
For 10.6, after the edit study, run the following sequentially.

```sh
python3 measure.py fresh
python3 layout.py fresh
python3 layout.py ordinary
python3 review.py fresh
python3 breakdown.py
python3 measure.py repeat
python3 review.py repeat
python3 audit_results.py --linked
```

The recorded layout series built both sets of controls first using
`--prepare` and ran them with `--sample`. The unsuffixed commands do
both. Review the CPU files for contention. The edit and fresh studies
wait up to two minutes for quieter conditions, and placement runs
up to 20 seconds. The wait is bounded and cannot guarantee isolation.

For stored evidence alone run `python3 audit_results.py`. It checks
the digest, rounds and phase sums for 24,486 service batches, including
the noisy edit pilot, and 168 isolated sums. It recomputes summary
tables and checks test counts. With linked builds present, `--linked`
also checks hashes for 151 distinct build labels, regenerates the
code signals and compares the two sets of disassemblies. Use this
repository revision for the historical scripts and the receiver sources.
