# Experiment 05 — Maintaining an activity grid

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
