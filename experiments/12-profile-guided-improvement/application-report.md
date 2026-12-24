# Experiment 12 — Spending an optimisation budget on ripgrep

[Plan](../../experiment-12-profile-guided-improvement.md) · [Grid pilot](grid-report.md) · [Decisions](NOTES.md)

**Main result.** On the first independent mix, delaying two kinds of
unnecessary work saved 19.7% of elapsed time. PGO alone saved 3.2%.
Together they saved 22.6%. The source changes still helped after a
workload shift and after an upstream change absorbed part of the work.

## 12.3 — What is worth changing?

**Aim.** Use the pinned 15.1.0 command line application to test whether
profiling changes our priority. The prior was to reduce formatting copies.
We used the release profile, locked dependencies, x86-64 Linux, system
allocator, one thread, normal file traversal and regular block-buffered
output. [Inputs](data/corpus.json) were frozen at a2e93c4. Each partition
contains 799 distinct .rs files from the Rust 1.85.0 source tree, grouped
by leaf directory. The [manifest](data/corpus.csv) identifies each file.
We exercise source search in a nested checkout on warm storage. The
mixes are hypothetical. Ancestor rules, depth and traversal costs matter.

Measure process launch through exit. Before timing compare full output
bytes, stderr and status on the same tree. Use /dev/null for timed output.
Sample one request per query and arm in shuffled order per round.
Discard five rounds and retain nine, using the grid scoring convention.
A primary training cycle has 12 literal hits, 12 deliberate misses, 10
regex counts and 6 requests printing frequent matches with line numbers.
Train B on this sequence. Timings exclude profiling and tests.

| Training request | A median ms | B median ms | A kernel cycle fraction | A readlink calls |
|---|---:|---:|---:|---:|
| Literal | 12.35 | 11.70 | 76% | 38 |
| Miss | 12.18 | 11.78 | 76% | 1 |
| Regex counts | 14.27 | 13.86 | 75% | 1,155 |
| Frequent output | 19.79 | 19.12 | 74% | 4,330 |

[Baseline](data/baseline-cases.csv) · [Sampling](data/train-hot.csv) ·
[Cycle counts](data/train-stat.csv) · [System calls](data/train-syscalls.csv)

PGO saved 3.9% on the weighted training time. Twenty profiled launches
per query gave 2,660–5,115 user samples per arm and query, including
unknowns. matched_dir_entry accounted for 5.4% of A literal user samples,
malloc 5.0% and memmove 4.4%. Even eliminating a 5% user cost entirely
might save only about 1.2% overall given the cycle split. Samples are
approximate guides. The separate perf stat probes include kernel cycles.
The strace runs supply counts only.

**Priority change.** Investigate repeated path resolution first. Even
without hyperlinks the printer constructs a cached canonical path on
first use per matching file. Interpolator.begin then discards it for
empty formats. The frequent-output run emitted 14,046 lines. The likely
driver is files with matches and path depth. The 7.6 ms gap to a miss
includes all additional output and matching work. Removing the whole
gap would save about 8% of primary time from that class alone. Test the
empty-format condition before constructing the value and keep debug
logging, active hyperlinks, headings and errors intact.

Second, test lazy construction of private ignore matchers. The literal
case made 2,283 statx calls, 2,270 unsuccessful. Ignore file probes
include .gitignore, .rgignore, .ignore and info/exclude. We cannot
assume absent files. Keep the probes and avoid building empty matchers
when no candidate exists. Expect a smaller benefit across all queries.
Leave BOM sniffing alone despite a three-byte read per file. Buffering
could change read-ahead and error behaviour. No call boundary or branch
hint has stronger support than these two opportunities.

### Reproduce

Use the [setup](setup.sh) and environment commands in the grid report.
Run `python3 corpus12.py`, `python3 app12.py baseline`,
`python3 app12.py pilot`, `python3 hotspot.py train A B` and
`python3 app_measure.py baseline`. Keep the same paths for path-sensitive
measurements. Commands are in [corpus12.py](corpus12.py). Private
outputs use `../../.lake/rust12`. The compiler and BOLT profiles serve
different purposes and are regenerated separately.

## 12.4 — Improve the profiled boundaries

**Aim.** Remove useless work while preserving search results. Two
individual implementations and one integration consumed three of the
five attempts. No hints were justified.

- [H](patches/hyperlink.patch) checks the interpolator's fixed format
  before asking for the path in the standard, summary and path printers.
  An empty format makes begin return inactive regardless of values.
  At debug log levels preserve path construction and its possible
  diagnostics. A non-empty format still uses the original writer checks.
- [I](patches/ignore.patch) constructs the private ignore builder on the
  first eligible filename. Preserve existence checks, Windows behaviour,
  error handling and addition order. With no eligible names these matchers
  have no rules. Gitignore.matched short-circuits on empty before using
  the root. The substitute has an empty root, so this equivalence is
  scoped to the internal matching callers. Revisit if exposing its path.

On [development](data/rg-dev-score.csv) H/A was 0.904 and I/A 0.973.
The [integration trial](data/rg-integration-score.csv) gave C/H 0.965,
C/A 0.878 and D/C 0.971. Retain both. Each patch and the combination
passed 1,165 upstream tests with three ignored. The [extra checks](edge12.py)
run the final executable on 18 cases, including nested ignore files,
Unicode, invalid bytes, active OSC 8 links, long lines, binary handling,
status and /dev/full. The reference failed comparison with itself
when JSON durations were included. Drop just elapsed and elapsed_total
from the parsed statistics. Compare the other JSON values and order,
and exact bytes on the other requests.

### First reserve

The [freeze](data/first-freeze.json) fixes ten builds. Each passed the
[fixtures](data/first-edges.csv) and the four [full outputs](data/first-truth.csv).
The [paired results](data/rg-first-score.csv) use median ratios with
second and eighth of nine rounds in brackets. These describe variability
on the same requests. They say little about variation across projects.

| Build | Literal ms | Miss ms | Counts ms | Output ms | Weighted ms | Requests/s | GNU size text bytes | Peak KiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [A original](data/app-A.json) | 12.48 | 12.46 | 21.15 | 21.67 | 16.02 | 62 | 4,870,199 | 6,640 |
| [B original + PGO](data/app-B.json) | 12.11 | 12.04 | 20.63 | 20.80 | 15.50 | 65 | 4,754,219 | 5,612 |
| [C both edits](data/app-C.json) | 12.04 | 12.04 | 13.55 | 14.65 | 12.85 | 78 | 4,872,075 | 6,588 |
| [D both + PGO](data/app-D.json) | 11.67 | 11.63 | 13.04 | 13.98 | 12.35 | 81 | 4,726,155 | 5,512 |

[Case times](data/rg-first-cases.csv) include process launch. Throughput
is the reciprocal of weighted latency. [Peak RSS](data/first-memory.csv)
uses the maximum of four separate GNU time probes. Disregard wait4 RSS
in the [timing rows](data/rg-first.csv), which includes the Python
launcher's high water. CPU 4's sibling 12 was idle for 834/834 ticks
[during scoring](data/rg-first-cpu.json). Development and integration
timing took 3.15 and 4.52 seconds, this comparison 8.35 seconds.
Build and training costs are in the individual build records.

**Result.** C/A was 0.803 [0.798, 0.809], D/B 0.797 [0.792, 0.813].
PGO complemented the source changes. B/A was 0.968 and D/C 0.968,
with paired interaction (D/C)/(B/A) 0.998 [0.985, 1.005]. D/A reached
0.774 [0.767, 0.780], saving over 5% on every request. H/A was 0.828,
I/A 0.972 and C/H 0.967. The smaller change remains worth keeping here.

The counts request matched 711 files. Across A, B, C and D it made
[5,344, 5,344, 1 and 1 readlink calls](data/first-calls.csv).
Output printed 22,784 lines (2.65 MB) and readlink fell from 4,767 to
one. Both retained the same statx, read and write counts. This explains
why the priority changed from copying to path resolution. Even a short
count per matching file paid for the path. Training [block counts](data/first-counts.csv)
for as_hyperlink went from [85934, 0] to zeros. In [linked code](data/first-linked.csv)
B expanded this symbol from 76 to 1,040 bytes and from_path lost its
separate symbol. In the timed B, objdump -Cd shows the call at
0x236cac inside as_hyperlink. Its slot 0x4ed1c8 resolves via readelf
-rW to 0x237060, std::sys::fs::canonicalize in nm -C. A instead calls
OnceCell::try_init at 0x2f534e. D kept a 67-byte accessor with the
helper call at 0x35f5ee.
PGO grew matched_dir_entry from 3,337 to over 18,800 bytes on both
sources while shrinking total text. Symbol sizes alone cannot identify
the cause of the 3% gain. Neither profile-use log showed mismatch warnings.

**Layout.** Relinking all four with [4](data/rg-layout4-score.csv)
and [52](data/rg-layout52-score.csv) byte build IDs gave D/A 0.769 and
0.775. Some symbol addresses repeated, so the test only samples limited
variation. The relocation-enabled parents Ar/A and Dr/D gave 1.008 and
0.998. [Ab/Ar](data/app-Ab.json) gave 0.984 [0.978, 0.990] and
[Db/Dr](data/app-Db.json) 1.004 [0.986, 1.015]. BOLT reordered blocks in
353 and 226 functions and raised GNU text totals to 5.97 and 5.76 MB.
Both profiles had zero trace mismatches. BOLT warned about 70 and 72
unanalysed relocations, hash collisions and stripped debug information.
It skipped 23 and 15 profiled functions respectively. No persuasive
case for adding that step to D. These two parents differ in source
and compiler profile, so we cannot isolate a source × BOLT interaction.

### Reproduce the improvement session

Run after 12.3. Use freeze commands only when collecting a new series.

```sh
python3 variants12.py rg H I
python3 app_bolt.py primary A
python3 edge12.py dev A B H I Ar Ab
python3 app_measure.py dev
python3 variants12.py C
python3 -c "from app12 import *; build('D','rg-C','primary')"
python3 app_bolt.py primary D
python3 application.py integration
python3 application.py first --freeze
python3 application.py first
python3 app_layout.py
python3 facts12.py first first A B C D H I A4 A52 C4 C52
python3 memory12.py first A B C D H I Ar Ab Dr Db
```

## 12.5 — Does retraining pay after a workload shift?

**Aim.** Raise the output share from 15% to 60%, holding counts at 25%.
Keep the old executables. On the new [training inputs](data/shift_train-truth.csv)
the output request made [5,504 readlink calls](data/shift_train-syscalls.csv)
in A and took [82 million kernel cycles](data/shift_train-stat.csv)
against D's 49 million. The original mechanism still warranted attention.
Keep C without repair. [Freeze](data/shift-freeze.json) Y and Z as the
retrained counterparts to B and D. Refresh BOLT on Ar and on a new Zr.

[Training counts](data/shift-counts.csv) distinguish two kinds of work.
The accessor ran once per printed line. The totals match exactly across
the 40 requests, 12 × 14 + 10 × 149 + 6 × 14,046 = 85,934 originally
and 3 × 9 + 10 × 315 + 24 × 8,743 = 213,009 under shift. Both edited
profiles recorded zero. Path resolution is cached within a file.
Measure files with matches and depth too when deciding if this matters.

| Shifted mix | Time ratio | Second to eighth | Interpretation |
|---|---:|---:|---|
| D/A, first reserve reweighted | 0.667 | 0.661–0.680 | Only proportions changed |
| D/A, independent reserve | 0.739 | 0.735–0.745 | Carry forward old builds |
| C/A | 0.771 | 0.758–0.777 | Source alone |
| Y/B | 0.998 | 0.995–1.007 | Retrain original |
| Z/D | 1.000 | 0.996–1.002 | Retrain edits |
| Z/A | 0.738 | 0.731–0.745 | Both changes, fresh PGO |

[New scores](data/rg-shift-score.csv) · [Original reweighted](data/rg-first-score.csv) ·
[Requests](data/rg-shift-cases.csv) · [Memory](data/shift-memory.csv) ·
[Fixtures](data/shift-edges.csv)

**Conclusion.** A took 17.52 ms and D 12.94 ms, about 57 and 77
requests/s. Reweighting correctly predicted a larger source benefit
but overstated it. [New outputs](data/shift-truth.csv) had 9,994
lines on the frequent query and 538 files for counts. A made only
[2,622 readlink calls](data/shift-calls.csv) for output. Its supposedly
selective literal now printed 259 lines. Class labels alone miss this
variation. The fresh PGO interaction was 0.996 [0.981, 1.002].
Retraining changed little even with 2.5 times as many accessor calls.
On the same parent Ar, [new BOLT](data/app-Ab2.json) / old BOLT was
0.997 [0.994, 1.013]. Db/Dr was 1.000 and [Zb](data/app-Zb.json)/Zr
0.998. Their parents differ. Retain the decisions here. Recheck when
hyperlinks are enabled, when searches mostly miss, when ignore files
are common or when output is dominated by a slower sink.

```sh
python3 shift12.py
python3 hotspot.py shift_train A D
python3 application.py shift --freeze
python3 application.py shift
python3 facts12.py shift shift A B C D Y Z
python3 memory12.py shift A B C D Y Z
```

## 12.6 — When an upstream change overlaps our patch

**Aim.** Test how much of the decision survives when the application
already addresses part of the cost. After developing H, we found
[mx's upstream change](https://github.com/BurntSushi/ripgrep/commit/7fa391dd8c628db7e3689267a877dbf67bf7138c).
R is its [three-line backport](patches/upstream.patch) onto the pin.
This isolates a real change in the standard printer. Results apply to
that backport, with no claim about the entire later release or novelty.

One [conflict](data/port.txt), one [repair](variants12.py). Drop H's
standard printer hunk, keep upstream's guard, reapply the other two
printer edits and I as T. Upstream also skips path diagnostics for an
empty format under debug logging. Preserve that decision for R and T.
The tested output contract excludes debug logs. R and T each passed
[1,165](data/tests-rg-R.json) [tests](data/tests-rg-T.json) with three
ignored. All eight [frozen builds](data/revision-freeze.json) passed
the [same fixtures](data/revision-edges.csv) and agreed on all four
[search outputs](data/revision-truth.csv). No new fixture was needed.

Regenerate S from R and U from T on the same primary training data.
The two instrumented builds took 7.87 and 7.89 s, training 0.72 and
0.69 s and final builds 7.34 and 7.31 s. These are local build times
with caches. The comparison took 5.96 s. Discard the old binary layout
for the new builds. Given the previous matched comparisons, stop the
post-link investigation here.

| Build | Counts ms | Output ms | Primary ms | GNU size text bytes | Peak KiB |
|---|---:|---:|---:|---:|---:|
| [R backport](data/app-R.json) | 15.75 | 14.19 | 13.30 | 4,870,583 | 6,588 |
| [S backport + PGO](data/app-S.json) | 15.42 | 13.67 | 12.95 | 4,750,183 | 5,720 |
| [T port](data/app-T.json) | 12.45 | 13.80 | 12.25 | 4,871,883 | 6,588 |
| [U port + PGO](data/app-U.json) | 12.18 | 13.09 | 11.74 | 4,726,039 | 5,504 |

[Paired scores](data/rg-revision-score.csv) · [Case times](data/rg-revision-cases.csv) ·
[Memory](data/revision-memory.csv) · [Linked symbols](data/revision-linked.csv)

**Conclusion.** On this new primary reserve C/A was 0.855. R/A was
0.926 and the incremental T/R 0.920 [0.902, 0.929]. T/C was 1.003.
The improvement shrank because the baseline caught up. R already cut
[readlink calls](data/revision-calls.csv) on printed lines from 4,317
to one. T still took counts from 2,145 calls to one. The corresponding
[training counts](data/revision-counts.csv) for the accessor in S were
exactly 10 × 149, all from the summary printer. U had zero. The path
printer has fixture coverage but no separate performance claim.

S/R was 0.971, U/T 0.964, U/S 0.912 and U/R 0.887 [0.876, 0.890].
Interaction was 1.003 [0.980, 1.007]. U and the old D were close
(U/D 1.003). Reuse the traffic description and tests, review callers
individually and measure the remaining opportunity against the current
baseline. A patch conflict here was useful evidence of work to delete.

```sh
python3 variants12.py R T
python3 -c "from app12 import *; build('S','rg-R','primary'); build('U','rg-T','primary')"
python3 application.py revision --freeze
python3 application.py revision
python3 facts12.py revision revision A B C D R S T U
python3 memory12.py revision A B C D R S T U
```

## What to carry forward

- **Start with a prediction.** On the grid the profile confirmed the
  existing source choice. On ripgrep, kernel time and syscall counts
  redirected effort away from formatting copies. We did not implement
  a competing formatter, so these measurements cannot put a number on
  the value of that prioritisation. The profiling runs include process
  and perf overhead. Only the separate timing rounds support speed claims.
- **Preserve a testable explanation.** Empty formats allow the caller
  to skip a conversion. The number of lines, files with matches and
  path depth help estimate its value. The operational evidence is the
  drop in readlink calls with unchanged output. Refresh these cheap
  checks before commissioning another round of optimisation.
- **Use the compiler as a complement.** PGO changed hot call boundaries
  and helped both sources here. Keep ordinary source checks and compiler
  PGO as separate choices. The grid hint recovered one branch direction
  with little benefit. Grid placement alone could reverse the ranking
  of PGO. The post-link experiments support keeping a placement check
  available for surprising changes. They provide little reason to add
  BOLT to a default build.
- **Keep small, repeatable records.** Record the parent hash for every
  binary profile, keep workload manifests independent of binaries and
  recompute paired scores from raw observations. These checks paid for
  themselves across both studies. There is no evidence here for a
  general profile store or automated drift policy.

All results are conditional on this [host and toolchain](data/environment.txt).
Only one corpus family, four queries per partition, warm files, one
thread and a fast output sink were tested. No estimate of production
traffic, multi-thread scaling or cold-cache performance follows.

### Check the records

From this directory run `python3 audit12.py` in a full checkout.
It checks the frozen manifests and fixture results and regenerates the
15 score tables in a temporary directory without rerunning the studies.
Use `python3 audit12.py --local` to check retained executables and
profile files too. A full reproduction needs the grid's Git history,
Debian tools including perf with branch stacks, strace, GNU time,
binutils, the pinned toolchains and network access for setup. The
corpus paths, filesystem iteration order and machine activity can
change absolute counts and timings. Compare builds on the same host
and tree. Do not replace a frozen manifest when auditing old results.
