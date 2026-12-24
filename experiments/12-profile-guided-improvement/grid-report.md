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

## 12.2 — What changes with placement?

**Aim.** Bound the interpretation of the compiler and source comparisons
and check what a separately profiled post-link rewrite adds.

Four [linker note sizes](grid_layout.py) reproduced the old query
effect. The normalised rectangle instructions matched within each
compiler configuration. A took 43.6–43.9 µs at width 2,305 for three
offsets and 68.8 µs with the first paddq at 55 modulo 64. At 4,095
the corresponding times were 76.6–76.7 and 121.1 µs. B showed the same
split. The default and 20-byte placement coincide here. See [sites](data/sites.csv),
[linked fragment hashes](data/grid-code.csv) and [times](data/layout-summary.csv).

In [separate perf runs](data/counters.csv) on 256 streams, A4 and A20
retired about 1.307 billion instructions and 161 million branches apiece,
yet needed 236 and 301 million cycles respectively. Similar branch
miss counts give little support to a misprediction explanation. These
are whole processes. We cannot isolate a hardware cause.

### Reserved evaluation

Freeze 9ccb797 fixes [all twelve binaries](data/grid-freeze.json)
before the new 36 cases. Each invocation pays for fresh snapshots,
validation, updates, queries and release. Check every timed digest.
Within 14 shuffled rounds drop five, average time per stream equally
within class, weight class times, then take paired ratios. Bands below
are second and eighth of nine ratios. The same observations are
reweighted under contrast. The sibling was idle for 1,523/1,526 ticks.

| Elapsed ratio | Primary | Band | Contrast |
|---|---:|---:|---:|
| B/A PGO on base | 0.956 | 0.954–0.964 | 0.963 |
| D/C PGO on joined | 0.926 | 0.920–0.941 | 0.934 |
| C/A known source | 0.779 | 0.777–0.782 | 0.848 |
| D/B known source under PGO | 0.757 | 0.746–0.771 | 0.824 |
| D/A combined | 0.722 | 0.719–0.733 | 0.790 |
| (D/C)/(B/A) | 0.970 | 0.959–0.983 | 0.972 |
| H/A hint | 0.993 | 0.988–0.999 | 0.987 |
| X/B contrast training | 1.000 | 0.990–1.008 | 1.008 |

[Scores](data/grid-score.csv) · [Cases](data/grid-cases.csv) ·
[Phase means](data/grid-phases.csv) · [Raw observations](data/grid.csv)

A to D moved primary time from 175 to 126 µs per stream. Joined beat
base by over 5% in all 36 cases but lost that much against dense alone
in 17. The primary C/G ratio was 0.991, contrast 0.936. Phase timing helped
confirm where to spend effort. No additional source decision beat the
unaided choice convincingly. Retraining reversed the branch decision
with little measured benefit even under contrast.

A follow-up repeated all four main arms at the four placements, with
no reselection. Primary [4](data/repeat4-score.csv), [20](data/repeat20-score.csv),
[36](data/repeat36-score.csv) and [52](data/repeat52-score.csv) byte
controls gave D/A of 0.874, 0.724, 0.893 and 0.803. C/A was 0.780–0.881.
B/A ranged from 0.956 to 1.042 and the interaction from 0.908 to 1.042.
The combined gain and the source gain survived. The apparent extra
benefit from PGO on joined is placement dependent.

A [separate memory run](data/grid-memory.csv) used GNU time on each of
the 36 requests per binary. A–D peaked at 3,888, 4,140, 4,020 and
4,020 KiB respectively. GNU size text totals were 374,790, 370,278,
374,762 and 370,490 bytes. A and D sustained about 5,710 and 7,910
streams/s at the primary weighted service times. These exclude input
parsing and process startup. Each invocation measured 12 streams at
width 1,237 and four at the larger widths, after three warm-ups.

### Post-link result

Use the [LLVM 19 recipe](https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/bolt/README.md)
with recorded user cycle branch stacks. Each parent got its own
primary training run. Both matched build ID and path and reported
zero mismatched traces. The wrapper and out-of-range events reduce
coverage. Both warned of 37 unanalysed relocations and seven profiled
functions that could not be optimised. BOLT changed block order in 52
and 37 functions respectively. The split fragments share demangled
names, so [grid-code](data/grid-code.csv) preserves both addresses.
The four packed operations remain in the hot rectangle fragments.

| Parent | Relocation link / ordinary | BOLT / parent | Primary result |
|---|---:|---:|---|
| [Ar](data/grid-Ar.json) | 0.887 | [1.107](data/grid-Ab.json) | 156 to 172 µs |
| [Br](data/grid-Br.json) | 0.999 | [0.938](data/grid-Bb.json) | 168 to 157 µs |

The relocation prerequisite alone moved the original packed loop from
55 to 39 modulo 64. BOLT moved Ar to 52 and Br from 55 to 19. Query
cost changed substantially in both directions. Track GNU size's text
total and file size as well as .text since BOLT moves code into other
sections. Ab and Bb grew to 6.49 MB on disk from about 0.70 MB each, with text
totals of 458,040 and 444,251 bytes respectively. One parent placement
per profile cannot establish reduced
sensitivity. Try BOLT on the larger codebase with matched parents.
Never subtract a BOLT speedup from a PGO speedup to infer layout share.

### Reproduce the second piece

```sh
python3 grid_layout.py bolt A B
python3 grid_layout.py pads A B C D
python3 grid_layout.py layout
python3 grid_score.py freeze
python3 grid_score.py reserved
python3 grid_layout.py repeat
python3 placement12.py
python3 diagnostics.py
python3 grid_memory.py
```

Run freeze only for a fresh replication. The score script also accepts
`reserved --analyse` to regenerate tables from saved times. The saved
[vectorisation remarks](data/remarks.json) are separate debug builds.
The timing claims use the linked normal executables.
