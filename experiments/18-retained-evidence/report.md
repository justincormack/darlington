# Experiment 18 — What is retained evidence worth?

[Plan](../../experiment-18-retained-evidence.md)

## 18.1 — Find a real performance reversal

**Aim.** Identify two deployments of the same interval API for which
the old implementation choice should differ. Extract the checked
external update from the [grid](../06-rust-grid/src/idiomatic.rs)
and reconstruct its [snapshot reference](evidence/reference.rs).
Keep the Rust slice and cell types and allow arbitrary retransmissions.
Packet decoding, scheduled scans and the rest of the service are
outside this experiment.

The [pilot](pilot.rs) rotates 16 precomputed random deliveries through
each kernel. A preliminary single repeated delivery made small dense
cases look unusually cheap. Changing IDs between calls avoids relying
on learning one sequence. The [retained rounds](data/pilot.csv) give
cells, visits, round, marked ns and snapshot ns. Exclude round zero.

| Cells | Visits | First visits | Snapshot | Paired ratio |
|---:|---:|---:|---:|---:|
| 65,536 | 256 | 3,014 ns | 12,194 ns | 0.24 |
| 32,768 | 4,096 | 4,095 ns | 7,715 ns | 0.53 |
| 32,768 | 32,768 | 87,139 ns | 38,050 ns | 2.29 |
| 32,768 | 49,152 | 131,573 ns | 55,315 ns | 2.38 |
| 65,536 | 98,304 | 272,875 ns | 123,314 ns | 2.20 |
| 8,192 | 12,288 | 31,078 ns | 11,952 ns | 2.60 |

**Decision.** Use sparse reports and reports with roughly 1.5 visits
per cell. Plain snapshot writes won decisively in the latter case.
This establishes a usable contrast without assuming a hardware cause.
Reserve different sizes and seeds for evaluating the maintainers.

## 18.2 — Separate the maintainers and the scoring

**Aim.** Make each additional evidence bundle the only planned
difference within an issue. [Packet generation](packets.py) fixes
the issue, smoke test and files. [Hashes](data/packets.json) and
[randomised order](data/plan.json) precede dispatch. Every maintainer
gets the [same prompt](prompt.txt) and a new directory. Running the
old model through Lake succeeded, including Interval.correct. Its
theorems concern the original increment and abstract lists. They
provide no certification of a submitted patch.

**Controls.** [Hidden tests](hidden.rs) compute expected cells by
finding the last occurrence of each ID independently. The controls
passed before release of the tickets. Compare a reverse walk or any
other correction repair with the snapshot, the distinct-only case
with a plain validated loop, and uniform workloads with the pilot's
favoured implementation. [Fixed controls and inputs](controls.py)
and [control results](data/controls.json) are held outside the
maintenance directories.
