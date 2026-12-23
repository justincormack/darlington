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
