# Experiment 12 — Rust grid pilot

[Plan](../../experiment-12-profile-guided-improvement.md) · [Predictions](NOTES.md) · [Environment](data/environment.txt)

## 12.1 — Calibrate the profiles and recover a branch decision

**Aim.** Could workload information improve on the safe choice from 10?
Use the recycled, single Borrowed service at dc47331, explicit O3, LTO
off, 16 codegen units, default allocator and one stream. Check the
[prior source hashes](../10-rust-compiler-optimisations/data) and pass
the target explicitly in all measured builds.

Each [primary](data/train-B.csv) and [contrast](data/train-X.csv) profile
represents 60 invocations × (61 measured + 3 warm-up) streams. Widths
769 and 4,095 have 2 and 0 queries respectively, with equal shares of
Early, Required and Audit. For dense scan, other scan, distinct and mixed,
the weights are 6/1/2/1 and 1/1/2/6. One mixed stream rejects one interval.
The executable parses hex once per invocation. Profiling includes startup.
The service timer excludes it. [Counters](data/profile-counts.csv) show
23,040 interval decisions, including 16,128 scans in primary and 4,608
in contrast. The untaken Owned implementation also has a record.
The driver runs only 60 times, against hundreds of millions of scan
iterations. These are execution counts, not shares of elapsed time.

The [ordinary training run](data/pilot-phases.csv) spent 75 of 120 µs
on updates for dense scans. Primary PGO left 76 µs there. Retain the
explicit step-one test. With external updates also costly, keep joined
as in 10. The profile confirmed our prior choice. It did not discover
a new traversal.

| Arm | Source | Training | Borrowed apply weights, scan / external | First dispatch |
|---|---|---|---|---|
| A | base | none | absent | je to scan |
| B | base | primary | 16,128 / 6,912 | jne to external |
| X | base | contrast | 4,608 / 18,432 | je to scan |
| H | base with cold_path on external | none | expected 2,000 / 1 | jne to external |
| C / D | joined | none / own primary | absent / 16,128 / 6,912 | je / jne |
| E / G | common checked length with split / dense guard | none | absent | je |

See [IR and linked signals](data/signals.csv). In A the tag test at
0x1ed14 branches to scan at 0x1ed17. B's test at 0x195d4 falls through
to the stride load. The hint recovers the direction but greatly overstates
the bias and cannot respond to the contrast mix. B retains the separate
scan and once helpers. The rectangle has four paddq sites in both.

On [development](data/development-score.csv), 24 cases at two widths
with eight queries, primary weighted H/A was 0.997, B/A 0.967 and
C/A 0.736. G alone reached 0.726. D/C was 0.943, a larger benefit than
we expected. Query time varied even for a change outside the query.
Keep H as an ablation only and test placement before interpreting this.

[Each source](data/grid-checks.csv) passed five Rust tests, 136 traces
and 7,505 replay batches using 10's separate test builds. Traversal and
write events agreed for 39,019 accepted and 5,897 rejected external
intervals. Each timed executable also passed 34 direct and checkpoint
traces. Diagnostic IR builds matched their own final executable hashes.
These checks reuse the model and test correspondence, without extending
the Lean proof to compiled code.

### Reproduction

Use this directory, the pinned Rust and Lean versions and the repository
history. Private files go to `../../.lake/rust12` (called `$W` in logs).
The setup script also prepares the later application study. BOLT is
extracted locally from Debian's package. No root install is needed.

```sh
sh setup.sh
sh environment.sh
python3 grid12.py pilot
python3 grid_checks.py variants
python3 grid_checks.py checks
python3 grid_score.py dev
```

The [build helper](common12.py) runs verbose Cargo, storing the full logs
locally. Each data/grid-ARM.json gives flags, hashes and times. Raw
profiles go to separate directories. Only the training invocations
precede merging. Use the numbered toolchain's llvm-profdata. The
machine's system LLVM is older. Check app.ll by codegen unit since
metadata numbers repeat. Inspect asm from the normal executable.
