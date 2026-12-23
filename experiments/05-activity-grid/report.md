# Experiment 05 — Maintaining an activity grid

The [held-out runs](#held-out-evaluation) favour tightly packed words.
Use current values for disjoint scheduled scans and a bounds-checked
snapshot for arbitrary retransmissions. Selective auditing preserved
the benefit. [Code placement](#control-for-code-placement) complicated
the case for padding. See [reproduction](#reproduction).

## Scheduled baseline

Can the cheap range proof and packed layout survive six consecutive update
and reporting cycles? [Decisions and reserved cases](NOTES.md) were fixed
before timing. Each stream has eight rows. A one-byte report supplies a
positive column stride repeated across the rows, or zero for an empty scan.
Counters start with deterministic full-width values, including the maximum
and its predecessor. Updates saturate. Row sums and the consumed digest wrap.
Both callers sample one old cell per interval. Early reads it before updating.
Required passes the old grid to the sampler after updating and explicitly
releases it then.

[Grid.lean](Grid.lean) shifts Experiment 03's range bound, separates adjacent
rows and proves that the actual higher-order scan folds that schedule.
The old proof concerned wrapping increments. Re-establishing agreement on
the remaining positions for saturating increments gives scanCorrect for
boxed storage. The address and alignedRow lemmas show that logical columns
exclude padding and an even pitch preserves a 16-byte base. These proofs
do not verify the C representation or the service IO.

[Service](Main.lean.in) and [two monomorphic instances](Layout.lean.in)
use the same scan. [Packed storage](words.c) uses little-endian words,
16 spare bytes for adjustment and metadata, and no resizing. Tight views
test the actual address. Padded views round the pitch to even and align
the payload inside each fresh allocation, including after copying. The
constructor checks alignment. The native view uses memcpy and delegates to
[Experiment 04's reduction](../04-efficient-primitives/reduce.c). Widths
are bounded to 65,536 for this eight-row x86-64 driver.

Run `python3 run.py baseline` here. Use the commit for each section to
reproduce its exact binary. The [runner](run.py) copies dependencies to
`../../.lake/activity`, compiles the native objects and runs Lake. Inspect
Main.lean, Main.ir, .lake/build/ir/Main.c and the three .asm files there.
The IR specialises columns to both updates. Generated C calls grid_write or
lean_array_set directly. Linked grid_sum tests pointer residue for tight
rows and index parity for padded rows. Both loops vectorise, using movdqu
and paddq for general addresses and memory operands to paddq for aligned ones.

The runner compared 140 streams against an untimed list-based boxed snapshot,
including widths 1, 7 and 17, empty scans, both row endpoints, saturation
and sum overflow. It checks every acceptance flag, row total and cell after
every interval. Each timed batch also checks its aggregate digest. The
[diagnostic binary](data/baseline-probe.csv) counts nonexclusive writes
and reduction paths outside timings. Early current took zero copies. Every
other policy took six. Padded producers reached the aligned reduction for
all 48 rows, including after copies.

### Measurement and results

[Host](data/machine.txt), [build times](data/baseline-build.csv),
[raw batches](data/baseline.csv), [per-stream medians](data/baseline-summary.csv),
[mix](data/baseline-mix.csv) and [decisions](data/baseline-decisions.csv).
All raw times are batch nanoseconds. Inputs are already in memory. Total
includes grid creation, decoding, both consumers and final destruction.
Setup includes producing the boxed checkpoint and converting it when
applicable. Update includes the old sample and any immediate release.
Other overhead remains in total. Five no-change Lake builds took 135 ms
median. Build rows use the local cache after development and forced relink.
No authoring time is inferred from these samples.

| Source and obligation | Fixed prediction | Boxed snapshot µs | Chosen µs | Excess over best fixed µs |
| --- | --- | ---: | ---: | ---: |
| Direct early | Padded current | 651 | 285 | 0 |
| Direct required | Padded snapshot | 655 | 302 | 0 |
| Checkpoint early | Padded current | 651 | 393 | 3.4 |
| Checkpoint required | Padded snapshot | 655 | 411 | 3.6 |

Costs average per-case medians. Ratios use paired round means. The best
checkpoint choices were tight current and padded current, both practical
ties with the prediction. Direct early padded current took 0.440
[0.434, 0.446] of boxed snapshot time. Tight current took 287 µs.
At width 4095 and stride 16 padding cut reporting from 13.8 to 11.6 µs,
with about 166 µs spent building the grid. Conversion paid over six cycles.
This comparison changes accessors and the reduction implementation as
well as layout. It gives little reason to require padding for a single
report. Preserve the scheduled path when external inputs arrive.

## Revision 1 — Delayed reports and retransmissions

Can checking arbitrary reports buy back the snapshot copy? [Reports.lean](Reports.lean)
uses a bounded six-interval window. One fragment for each interval arrives
in order, then its remaining fragment arrives in reverse interval order.
We close the window after all twelve fragments. Each carries an interval byte
and little-endian 32-bit logical IDs. Framing and interval tags are trusted.
Decoding and reassembly are charged to setup. The oracle uses the original
logical lists independently of this decoder. Scheduled input retains its
range path. Run `python3 run.py external`.

The range proof still checks unchanged. A retransmission across fragments
refutes the distinctness premise (repeated_invalid). Both policies check
bounds before any write. Checked additionally builds a byte-per-cell
bitmap via an intermediate Lean array and uses current only on distinct IDs.
A repeat falls back to snapshot. The final mixed interval has a duplicate
before an invalid ID. Rejection preserved every cell and emitted the previous
totals. The physicalBound lemma connects validated IDs to the padded grid.
Decoder, bitmap and fallback behaviour were tested, without a refinement
theorem. All 360 differential streams passed, including scheduled regressions.

| Source and caller | Predicted padded snapshot µs | Best tight snapshot µs | Excess µs |
| --- | ---: | ---: | ---: |
| Direct early | 1228 | 1008 | 221 |
| Direct required | 1233 | 995 | 238 |
| Checkpoint early | 1483 | 1209 | 273 |
| Checkpoint required | 1492 | 1190 | 302 |

Our prediction missed the cost of logical-to-physical ID translation.
Generated C in the external padded loop contains Nat division and remainder
per write, even when the width is even. Tight storage uses the ID directly.
At width 4095, stride 1, distinct reports and early release, padded snapshot
spent 2314 µs in updates versus 1467 µs tight. The difference is consistent
with the translation overhead, though the layouts also differ physically.
Across the direct early mix, checking raised tight total time from 1008
to 1189 µs despite reducing copies from six to zero for distinct streams
and four to two for mixed ones. Required callers kept all copies.
Prefer tight snapshot for this external format. Reconsider the decision
if a producer supplies row coordinates or guarantees uniqueness.

[Builds](data/external-build.csv) include 158 ms median cached Lake time.
[Samples](data/external.csv), [cells](data/external-summary.csv),
[copy probes](data/external-probe.csv), [mix](data/external-mix.csv)
and [decision scores](data/external-decisions.csv) compare policies within
this revision. Absolute times across revisions also include machine variation.

## Revision 2 — Overlapping rectangle totals

Do repeated row reductions justify a padded producer? Each interval now
emits the eight row totals and one or eight rectangle sums, all modulo
2⁶⁴. Each rectangle uses six consecutive rows, starting at (interval +
query number) modulo three. The left column is fixed at zero or one for
the stream. Width is one less than the grid width so both cases read
equally many cells. We kept the [fixed mix](NOTES.md) of scheduled
scans for timing and included external streams in the differential checks.
Run `python3 run.py queries && python3 contrasts.py`.

The range and external proofs needed no repair. An assumption that every
slice inherits row alignment would be false. [Rectangles.lean](Rectangles.lean)
reuses the earlier word-offset theorem to show exactly when it survives
and separately bounds the row and column ranges. Generated grid_sum still
selects by physical word parity on padded rows and actual pointer bits on
tight rows. All 720 test streams passed, including comparisons of each
rectangle against a cell-by-cell boxed sum.

[Probes](data/queries-probe.csv) record the starting index of each packed
reduction as per-row counts. For eight queries the edge rows are visited
22 times each, the adjacent rows 38 times and the four middle rows 54
times. These include six full reports per row. Of 336 reductions on
padded storage, all 336 qualify at column zero and only 48 qualify at
column one. On tight 4095-wide rows 168 qualify at either offset.

The [initial run](data/loaded/queries.csv) overlapped heavy unrelated CPU
use. After it ended we repeated the whole matrix, retaining both runs.
[CPU samples](data/queries-cpu.csv) from /proc/stat show about 8% aggregate
busy time in the repeat. [Builds](data/queries-build.csv) took 134 ms
cached. See [batches](data/queries.csv), [cell medians](data/queries-summary.csv),
[contrasts](data/query-effects.csv), [mix](data/queries-mix.csv) and
[fixed decisions](data/queries-decisions.csv).

| Source and caller | Padded choice µs | Fastest fixed µs | Excess µs |
| --- | ---: | ---: | ---: |
| Direct early current | 328.1 | 325.9 | 2.2 |
| Checkpoint early current | 432.7 | 432.7 | 0.07 |
| Direct required snapshot | 343.9 | 342.5 | 1.5 |
| Checkpoint required snapshot | 453.7 | 450.8 | 2.9 |

**The expected alignment gain reversed.** At width 4095, stride 16 and
eight queries with direct early current, padded versus tight query time
was 1.142 [1.141, 1.153] at column zero and 0.869 [0.857, 0.884] at
column one. Total ratios were 1.056 and 0.965. Averaging hides the reversal.

### Control for code placement

Run `python3 recheck.py` after the query build. A [separately linked
general-only control](data/control-effects.csv) changed time even at column
one where both callers already used general loads. Disassembly showed the
general loop moved. We therefore used one executable per compiler flag
with a process-start switch for the forced general path. Both runs use
identical padded data geometry. Only reduce.c receives the extra flag.
Inspect `objdump --disassemble=general placed32` and the corresponding
aligned and placed64 bodies in the scratch directory.

| Function alignment | Width 4095 column 0 query µs | Forced general µs | Paired ratio |
| --- | ---: | ---: | ---: |
| [32 bytes](data/placed32-effects.csv) | 69.4 | 67.2 | 1.032 |
| [64 bytes](data/placed64-effects.csv) | 124.6 | 124.3 | 1.003 |

The two reduction loops start 16 or 48 bytes into a 64-byte block
respectively. The same instruction sequences changed time substantially.
This experiment does not identify the exact microarchitectural cause.
[Raw 32](data/placed32.csv) and [64](data/placed64.csv) samples include
column one as a negative control. Both ratios there are within 1% of one.
The speed difference in Experiment 04 also needs a placement control before
attributing it to data alignment. Prefer tight storage for the mixed workload.

## Revision 3 — Keep selected originals for audit

Can current still save copies when some originals must survive later writes?
We retained the pre-update grids for intervals 0 and 2, read all their row
totals after interval 5, then released both. The early control ran in the
same binary. [History.lean](History.lean) lifts scanCorrect to arbitrary
lists of scheduled strides and retention flags, including empty intervals.
It needed preservation of size between steps. The theorem covers archived
and final boxed values. Native ownership and delayed sampling remain
empirical. All 720 differential streams passed. Tests check each archived
cell and row sum after the intervening updates.

Run `python3 run.py audit` and `python3 lifetime.py`. The [probes](data/audit-probe.csv)
caught two unexpected behaviours during development.

* Importing the executable history model made Lean reuse a specialised scan
  in History.c. Our instrumentation of Main.c then missed boxed copies.
  History is now an independent default Lake target, checked with each
  build. The runner checks exact event counts for every sampled policy.
* Computing the expected initial grid inside the audit test reused the
  producer's boxed value. Even with tests disabled, IR incremented its
  reference count before the loop and passed it to the later archive
  consumer. [Reconstructing the pilot](lifetime.py) gives one copy for
  early current across both widths and strides. A separate noinline
  verifySaved removes it. See [paired events](data/lifetime.csv) and
  compare Pilot.ir with Main.ir.

| Scheduled mix | Early µs | Audited µs | Copies early / audited |
| --- | ---: | ---: | ---: |
| Boxed snapshot | 1104 | 1181 | 6 / 6 |
| Tight current | 321 | 330 | 0 / 2 |
| Checkpoint to tight current | 425 | 440 | 0 / 2 |

Tight current ranked first in all four [decisions](data/audit-decisions.csv).
The audited direct ratio to boxed snapshot was 0.280 [0.278, 0.284].
Tight snapshot was only 12 µs slower on average. At width 4095, stride
16, eight column-zero queries, two copies added 524,160 payload bytes.
Tight current update time rose from 38 to 49 µs, reading the archive
took 6.2 µs and final disposal took 0.09 µs. Most of the gain over boxed
storage survives selective retention.

[Cached builds](data/audit-build.csv) took 135 ms median.
[Raw streams](data/audit.csv), [CPU](data/audit-cpu.csv),
[phase times](data/audit-summary.csv) and [mix](data/audit-mix.csv)
include the audit consumer. We also ran `python3 run.py replay` to repeat
revision 1 with the new binary, zero queries and [CPU logging](data/replay-cpu.csv).
All 360 differential streams passed. On the [repeated external mix](data/replay-mix.csv)
direct early tight snapshot took 509 µs against 599 µs checked and 868 µs
boxed snapshot. Tight snapshot still [won all four comparisons](data/replay-decisions.csv).
The revision 1 ordering survived the change in load and linked code.

## Held-out evaluation

We fixed both choices in [NOTES.md](NOTES.md) before the audit run.
For each producer we used the same policy across widths, densities, query
counts, offsets and audit obligations. The reserved triples of width,
stride and query count were (1023, 7, 3), (2048, 3, 5) and (3073, 11, 2).
Each received equal weight at both offsets. No timing predictor or
per-input oracle chose the kernel. A command-line flag fixes the policy
in this common benchmark executable, so its ordinary control flow is
included. This study does not claim elimination of the flag branch.

| Input and caller | Boxed snapshot µs | Tight direct µs | Boxed checkpoint to tight µs |
| --- | ---: | ---: | ---: |
| Scheduled early | 690 | 169 | 260 |
| Scheduled audit | 742 | 177 | 273 |
| Mixed external early | 718 | 223 | 321 |
| Mixed external audit | 757 | 228 | 323 |

**The chosen fixed policies ranked first in all eight comparisons**, with
zero measured excess over the fastest eligible fixed policy for each
source and caller. The direct audited scheduled ratio to boxed snapshot
was 0.237 [0.235, 0.251]. For audited external reports the ratio was
0.301 [0.294, 0.303]. These differences include packed production,
access, reduction and destruction. Within packed storage the margins
are smaller.

* **Scheduled scans** use current. Against padded current the direct
  audited ratio was 0.985 [0.951, 1.014], a practical tie. Against tight
  snapshot it was 0.936 [0.897, 0.951], just crossing the practical margin.
  Audit retained two copies instead of six.
* **Mixed external reports** use snapshot after bounds checking. Its
  direct audited ratio to tight validation was 0.809 [0.800, 0.821].
  Both copied four times. The only two distinct nonempty intervals
  were also the two selected for audit, so checking could save no copy.
  The ratio to padded snapshot was 0.868 [0.859, 0.884].

| Evidence | Scheduled | Mixed external |
| --- | --- | --- |
| Stream batches | [Raw](data/held-scan.csv) | [Raw](data/held-mixed.csv) |
| Phases | [Medians](data/held-scan-summary.csv) | [Medians](data/held-mixed-summary.csv) |
| Copies and row visits | [Probes](data/held-scan-probe.csv) | [Probes](data/held-mixed-probe.csv) |
| Choice and excess | [Scores](data/held-scan-decisions.csv) | [Scores](data/held-mixed-decisions.csv) |
| Alternatives | [Paired ratios](data/held-scan-paired.csv) | [Paired ratios](data/held-mixed-paired.csv) |
| Compilation | [Builds](data/held-scan-build.csv) | [Builds](data/held-mixed-build.csv) |

### Reproduction

Run from this directory with the repository toolchain, Python 3, GNU
objdump and bundled leanc on Linux x86-64. The default pins one available
CPU. Set BENCH_CPU to select another. Commands that benchmark replace the
corresponding CSVs. The first three stages have distinct linked binaries.
Use commits 80607b5 for baseline, 575e752 for external and 46f76ce for
queries and the placement control. Use the final tree for the audit,
replay and held-out runs.

```sh
python3 run.py audit
python3 lifetime.py
python3 run.py replay
python3 run.py held-scan
python3 run.py held-mixed
python3 verify.py
```

To check stored data without benchmarking, run `python3 verify.py` and
`python3 run.py STAGE --analyse` for any of the seven stage names.
The two held-out runs passed 560 differential streams each, including
small edge cases and scheduled regressions. [verify.py](verify.py)
independently models active sets, sums, saturation, rejection and archives
with Python integers. It checked 22,400 recorded batch digests across all
seven stages and the initial loaded query run. Digest agreement complements
the runtime cell comparisons. It cannot certify the FFI or compiler.

### What changes next

Carry the tight grid and both producers into the Rust comparison. Start
at the reduction boundary, keep the existing decoding and audit consumers
and compare the same input slices in one binary where possible. Record
both payload residues and loop addresses. Test address-sensitive results
again after relinking. The lifetime probe also needs to follow the
specialised code if it moves across modules. These two checks have more
immediate value here than a general selection library.
