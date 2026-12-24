# Experiment 17 — Can source optimisation replace compiler work?

[Plan](../../experiment-17-compiler-effort.md) · [Host](data/host.txt) ·
[Reproduce and audit](reproduce.md) · [Conclusions](#conclusions)

**Only the grid needed a source change to qualify at a cheaper
compiler level in the ordinary linked builds.** Borrowing let it
meet the aggregate runtime target at O2, saving 3.8% on one clean
build and two edits. Moving the code changed whether the original
already qualified. Original ripgrep and Unicode already met the
target at O1 and O2 respectively.

Of twelve initial comparisons, eight showed little change in the
benefit of extra compiler effort, two showed greater benefit and
two were unclear. Borrowing consistently increased the
benefit of moving the grid from O1 to release. The [matrix](#runtime-at-the-initial-revision)
and [pipeline choices](#keep-a-single-choice-through-both-edits)
answer different questions.

## 17.1 — Scope and controls

**Aim.** Separate target attainment from a change in marginal return
to the compiler. The grid and ripgrep reuse source work from 07–12.
The third case is the Unicode table generator shipped in the Rust
1.85.0 source tree. It builds independently with a [locked dependency
set](unicode.lock). A feasibility run on Debian unicode-data 15.1.0-1
produced byte-identical tables twice (6,372 reported table bytes).

**Decision.** Use complete table generation with local Unicode data.
Keep optional test-file generation outside this workload. In all
three applications keep ordinary release as the target and use
ThinLTO as the high-effort configuration. In 12 the reported PGO
ratios B/A and D/C were both about 0.968. Combined gains there are
consistent with little interaction on a proportional scale. Test
the interaction directly here.

### What changes in source?

[Recipes](sources.py) · [Tree and replay identities](data/sources.json) ·
[Workloads](inputs.py) · [Input identities](data/inputs.json)

* **Grid.** Build one concrete service at a time from 06 with 09's
  two-delivery receiver. O materialises reports. I borrows fragments.
  D adds 10's [separate traversals and dense scan](../10-rust-compiler-optimisations/variants.py).
  Use six geometries for dense and strided scans, distinct and mixed
  reports, audit and ordinary callers. No cross-stream reuse.
* **Search.** Start at ripgrep af60c2d. I applies 12's [hyperlink
  edit](../12-profile-guided-improvement/patches/hyperlink.patch).
  D adds the [lazy ignore builder](../12-profile-guided-improvement/patches/ignore.patch).
  Use two newly created copies of 12's 799-file first partition with
  four query patterns. It is a known corpus with different queries.
  The CLI contract excludes debug logs, inaccessible paths and
  concurrent changes. Avoid treating replicas as independent programs.
* **Unicode.** I replaces repeated pairing of adjacent scalar ranges
  with [one pass](merge.rs) over valid nonempty ordered ranges. After
  each step the prefix contains the maximal coalesced runs so far.
  D also [skips irrelevant ranges](filter.rs) before expansion.
  In ucd-parse 0.1.14 the expander copies the opening record, changing
  only codepoint and name. On well-formed paired endpoints, if no
  boundary can contribute a selected category or simple mapping,
  neither can any expanded row. Special casing is handled separately.
  Otherwise retain all rows. Test this fallback with a synthetic
  numeric range. Only official table generation is timed.

I and D are choices of implementation. The extra changes in D could
also be committed directly. A separate control starts from O, applies
both steps and compares the complete file set with D constructed
from I. All 45 replays matched, including after both edits. Median
time including copying and hashing was 1.0 ms for the grid, 26.2 ms
for search and 0.95 ms for Unicode. No compiler time is charged for
unused alternatives. These checks establish reproducibility of the
source, not correctness of its transformations.

### Measurement commitments

[Build runner](build.py) · [Fixed toolchain](data/host.txt)

Run three shuffled sequences per cell using eight Cargo jobs on
Debian 13, Ryzen 7 255, x86-64, rustc 1.99.1 and LLVM 23. Rotate the
first application across rounds. Each sequence removes the Cargo
target and starts at a fixed path with dependencies already fetched.
Keep the target for the next three invocations. First make no change,
then change the caller, then the inner implementation. Leave the
caller change in place. Count wall time from Cargo invocation through
linking. Record GNU time CPU and maximum RSS and actual compiler
invocations. A no-op is a cache check. A warm release rebuild uses
Cargo artefact reuse without enabling rustc incremental mode.

| App | Caller edit | Further implementation edit |
|---|---|---|
| Grid | Invalid repetition diagnostic | Wrapping reduction iterator |
| Search | Refactor broken-pipe handling | Express empty ignore set via length |
| Unicode | Missing output argument diagnostic | Iterate over mappings by reference |

All intended diagnostics must agree across implementations within
a revision. These are small local edits. The Unicode tool is a single
binary crate, so neither edit can save compilation of a separate
application library.

### How the interaction is measured

Take the time at the higher effort setting divided by the time at
the lower effort setting on a given source. A ratio of 0.9 is a 10%
saving. Divide the improved source ratio by the original source ratio.
An interaction of 1 means the same proportional effect. A value over
1 means the compiler step helped less or hurt more. Always check the
underlying ratios before calling that substitution.

Use the geometric mean of paired job times in each complete round.
Resample the nine whole rounds together across sources and profiles
10,000 times. Report the median paired interaction and percentile
95% interval. For a change of at least 3% with an interval excluding
one, label the marginal effect more or less favourable. A full
interval within 0.97–1.03 is small. Other effects remain unclear.
The [calculation](score.py) also keeps absolute changes in arithmetic
mean nanoseconds per job. The rounds estimate sampling noise on these
workloads. They do not measure uncertainty across installations. No
multiplicity correction is applied. Use the three applications as the
unit for discussing prevalence.

For pipeline choice, take the cheapest eligible median of three build
times. Include a fresh replay from O for D on each changed state as
a conservative charge, and expose raw Cargo costs too. Keep one target
across all sources at each state. A no-op simply reuses the clean
binary. Do not count it as a new runtime study. Interleave the nine
configurations in each case and state after one warm-up. Use the same
nine paired rounds for qualification and reporting. This is an
observed search with a stricter eighth-of-nine sensitivity, without
an independent estimate of the winner's future performance.

### Re-reading Experiment 12

[Reanalysis](data/prior.csv) · [Grid rounds](../12-profile-guided-improvement/data/grid.csv) ·
[Search rounds](../12-profile-guided-improvement/data/rg-first.csv)

Apply the new interaction calculation to 12's original primary
weights and nine retained rounds. Keep its arithmetic workload
averages. These are prior observations, outside the new matrix.

| PGO | Original saving | Improved saving | Interaction [95% interval] |
|---|---:|---:|---:|
| Grid | 4.41% | 7.45% | 0.970 [0.959, 0.983] |
| ripgrep | 3.24% | 3.21% | 0.998 [0.985, 1.005] |

The grid just clears the 3% complementarity threshold before rounding.
In ripgrep, both changes helped and their proportional interaction
was small. The effect of a particular PGO application need not predict
the effect of raising the optimisation level or adding link-time work.

## 17.2 — What does extra compiler work cost?

**Aim.** Compare measured preparation and inspect representative
regions of the linked code. An unchanged command, caller edit and
implementation edit follow every clean build.

### A source change can raise or lower compilation cost

For the grid library edit, the derived source took 379–383 ms at
O1 across three trials, against 346–347 ms on O. The median penalty
was 10.4%. At ordinary release it took 391–394 ms against 415–416 ms
on O, a median saving of 5.7%. At ThinLTO the two ranges overlapped.
This comparison excludes the extra millisecond for deriving D.
In the same experiment the caller edit rebuilt just the binary.
The extra cost depended on the invalidated code as well as the source.

The [linked checks](linked.py) inspect symbol ranges with nm and
objdump, directly on the binaries used for runtime. At ordinary
release the Unicode merge went from 898 to 239 bytes and from
nine to five static calls. With O1 it shrank from 993 to 209 bytes.
At ordinary release ripgrep's add_child_path grew from 8,596 bytes
on O and I to 9,207 on D. A branch can save work by skipping
construction even if the enclosing function grows.

In the grid the non-tracing stream on I and D had the same size
within each profile. Each contained eight packed quadword adds at
ThinLTO and none at the other two levels. Out-of-line routines are
outside that count. Symbol boundaries and code placement varied.
These observations identify changes in lowering. They cannot
establish a cause for timing differences.

### Rebuild prices

[All medians and ranges](data/compile.csv) · [Individual invocations](data/builds/) ·
[Linked sizes and instructions](data/linked.csv)

The primary matrix used 324 Cargo commands. The three builds of each
source, profile and state produced identical binary hashes. All 81
unchanged commands compiled zero units. The table gives median wall
milliseconds on O, excluding setup and tests.

| Application | Profile | Clean | Unchanged | Caller | Inner |
|---|---|---:|---:|---:|---:|
| Grid | O1 | 394 | 15 | 189 | 347 |
| | Release | 447 | 15 | 212 | 415 |
| | ThinLTO | 1,518 | 15 | 1,356 | 1,469 |
| ripgrep | O1 | 6,518 | 33 | 1,980 | 2,652 |
| | Release | 7,484 | 32 | 2,319 | 3,040 |
| | ThinLTO | 8,592 | 33 | 4,896 | 5,424 |
| Unicode | O1 | 1,067 | 16 | 474 | 481 |
| | Release | 1,260 | 15 | 582 | 585 |
| | ThinLTO | 2,510 | 16 | 1,944 | 1,940 |

ThinLTO cost ripgrep 15% extra wall time on a clean build and 111%
extra on a caller edit. That edit compiled one unit in both cases
but consumed 33.1 CPU seconds with ThinLTO against 12.25 at release.
Cache hits alone give little information about iteration cost.

Comparing I and D separately with O at fixed compiler settings,
only the two grid results above moved median Cargo wall time by
over 5% across 54 comparisons (three applications, three profiles,
three builds that do work and two alternative sources). With three
repeats, small differences in price are weak evidence for ranking
alternatives. The dominant build decision here was the compiler
configuration.

## 17.3 — Does extra compiler effort become less valuable?

**Aim.** Measure the change in compiler benefit at each boundary.
Also check whether each implementation meets the 105% runtime ceiling
relative to original release on that application and revision.

![Paired runtime relative to original release and build cost by profile](effort.svg)

### Runtime at the initial revision

Percent of original release, lower is better. O1 changes opt-level
alone. Release uses O3. ThinLTO adds cross-crate optimisation to O3.
The [full matrix](data/main-target.csv) includes both edits and the
[case results](data/main-cells.csv) retain absolute medians.

| Application | Source | O1 | Release | ThinLTO |
|---|---|---:|---:|---:|
| Grid | Original | 137.9 | 100.0 | 98.8 |
| | Direct | 120.0 | 83.2 | 83.5 |
| | Derived | 105.9 | 78.0 | 78.4 |
| ripgrep | Original | 104.3 | 100.0 | 99.6 |
| | Direct | 86.0 | 81.6 | 80.7 |
| | Derived | 82.8 | 79.0 | 78.7 |
| Unicode | Original | 117.8 | 100.0 | 99.0 |
| | Direct | 117.5 | 100.8 | 96.8 |
| | Derived | 107.4 | 93.8 | 93.6 |

O1 already qualified on ripgrep. The direct source change bought
18 percentage points of additional margin. Its clean O1 regex count
took 69–70% of original release on both file copies. A no-match
search took 104–105% (105.35% on the first copy). Deferring the
ignore builder as well brought those two misses to 100–101%.

The grid and Unicode missed at O1 even on D. The grid qualified at
O1 after the second edit (104.5%). That aggregate hides a strided
scan at 206% and distinct external updates at 53%. A per-case
service guarantee would require a different search.

### Marginal return

The table gives the paired **interaction** for each change of
compiler settings, with its resampling interval. Ratios below one
favour the extra compiler effort on the improved source. The
[effects](data/main-effects.csv) include the original and improved
runtime ratios and the [breakdown](data/main-detail.csv) separates
workload classes. Medians of ratios can differ from ratios of medians.

| Application | Step | I relative to O | D relative to O |
|---|---|---:|---:|
| Grid | O1 → release | **0.955** [0.953, 0.964] | 1.015 [1.013, 1.027] |
| | Release → ThinLTO | 1.017 [1.007, 1.022] | 1.016 [0.998, 1.025] |
| ripgrep | O1 → release | 0.985 [0.983, 0.997] | 0.997 [0.990, 1.003] |
| | Release → ThinLTO | 0.998 [0.985, 1.006] | 1.002 [0.994, 1.006] |
| Unicode | O1 → release | 1.010 [0.976, 1.054] | 1.037 [0.954, 1.066] |
| | Release → ThinLTO | **0.969** [0.950, 0.996] | 1.012 [0.988, 1.028] |

* **Grid borrowing complemented release.** Raising O1 to release
  saved 27.5% on O and 30.6% on I. On one of each job it saved an
  average of 77 and 85 µs per stream respectively. External reports
  explain much of this. The step saved 10% on O and 29% on I for the
  distinct external case. Strided scans went the other way. The
  aggregate interaction on I stayed below one after both edits
  (0.941 and 0.921). Adding split traversal and the dense scan
  changed that result. On clean D the step saved 26.3% or 62 µs.
* **ripgrep had little interaction.** All four adjacent effects were
  small at each of the three states. Release still saved 4.1% on O
  and 4.6% on D in the initial state, about 0.90 and 0.85 ms per job.
  The large source saving survived either compiler choice.
* **Unicode was less clear.** For D, the O1 to release saving fell
  from 27.5 to 20.8 ms. The proportional interval includes one.
  After the caller edit it suggested less compiler benefit, then
  became small after the inner edit. ThinLTO saved 1.6 ms on O
  and 5.0 ms on I initially. This marginal example of complementarity
  failed to clear the same threshold after either edit.

Count the two adjacent steps for both improvements per application.
The O1 to ThinLTO contrast reuses both steps and is excluded here.

| State | Small | More favourable | Less favourable | Unclear |
|---|---:|---:|---:|---:|
| Initial | 8 | 2 | 0 | 2 |
| Caller edit | 7 | 3 | 1 | 1 |
| Further inner edit | 6 | 3 | 0 | 3 |

These comparisons share controls and the edited states reuse much of
the same code. The counts describe three selected applications.
They also need interpretation. The caller edit made ThinLTO **11.2%
slower** than release on the original grid. A smaller slowdown on I
(4.1%) counts as more favourable. On D there was a 2.9% gain. This
prompted a placement check before attributing the interaction to
source or compiler behaviour.

### Correctness and sampling

[Checks](workloads.py) · [Suite results](data/tests.json) ·
[Timing protocol](measure.py) · [Sibling ticks](data/main-sibling.csv)

All 81 primary executables passed their checks. These include
17 grid traces and model digests, exact search outputs, 18 additional
search cases with variable JSON elapsed times removed, and identical
generated Unicode tables on both official and synthetic inputs across
implementations. Check the intended diagnostic changes separately.
The [suite runner](suites.py) also ran clean and final sources on O,
I and D in separate development builds. Each grid run passed four
library tests. Each ripgrep run passed 1,165 tests with three ignored.
The Unicode generator has no upstream test suite. The evidence is
scoped to these inputs and checks.

Raw paired rounds for [grid](data/main-grid-timing.json),
[search](data/main-rg-timing.json) and [Unicode](data/main-unicode-timing.json)
include execution order and binary hashes. CPU 12, the sibling of
the measurement core, registered at most three active ticks per
application across the nine measured rounds.

## 17.4 — Cheapest qualifying builds

**Aim.** Choose a single source and profile that meet the same 105%
objective in each of the three states. Minimise the sum of the
median clean build, caller rebuild and inner rebuild. The unused
no-op would add 15–33 ms. Count a fresh derivation each time for D.
Prices exclude the research, test and measurement effort.

O1 failed for every source in at least one state for grid and Unicode.
The planned [O2 search](bridge.py) added 72 Cargo commands and 18
executables. All passed the same checks. For those two applications use
new matched rounds with all four profiles. Retain the original
ripgrep rounds. This gives [33 configurations](data/compile.csv) and
[99 timed builds](data/builds/) across the two stages.

### Keep a single choice through both edits

[Qualifying choices](data/retained.csv) · [O2 panel](data/bridge-target.csv) ·
[Additional interactions](data/bridge-effects.csv)

Each source column gives its own cheapest qualifying pipeline, in
milliseconds. The last column compares the lowest observed price with
ordinary release on the original. Small differences between source rows
can be within the variation across build sequences.

| Application | Original release | Best O | Best I | Best D | Saving |
|---|---:|---:|---:|---:|---:|
| Grid | 1,074 | Release 1,074 | O2 1,033 | O2 1,038 | 3.8% |
| ripgrep | 12,844 | O1 11,149 | O1 11,146 | O1 11,229 | 13.2% |
| Unicode | 2,426 | O2 2,410 | O2 2,369 | O2 2,397 | 2.4% |

* **Grid.** This was the one observed change of required compiler
  level. O2 on O took 106.0% of release initially, then 102.8% and
  104.97% after edits. On I it took 81.7%, 86.6% and 78.2%. The
  change in marginal benefit depended on the boundary. Initially O1
  to O2 saved 23.2% on O and 31.9% on I. Raising O2 to release saved
  5.7% on O and cost 2.0% on I. That last interaction reversed on
  the caller edit. The grid's 5 ms price gap between I and D is
  smaller than the observed variation across build sequences.
* **ripgrep.** Almost all the build saving was available without
  changing source. O1 on I and O differed by 3 ms in the summed
  medians. In fact the three complete sequences ranged from 11.200
  to 11.231 s on I and 11.099 to 11.192 s on O. Summing medians
  can give a different order from timing complete sequences. Choose
  between these implementations on runtime and maintenance grounds.
* **Unicode.** All sources needed O2 or above. O2 on the original
  saved only 0.7% of build time. The derived change reduced the
  first O1 to O2 runtime saving from 15.3% to 10.7%, with interaction
  1.052 [1.043, 1.075]. D at O1 still missed the target. The weak
  initial I and ThinLTO interaction was unclear on this repeat.

### Warm edit choices and sensitivity

[Per-state choices](data/choices.csv) · [Price ranges and alternative targets](data/sensitivity.csv)

| Lowest observed cost | Clean | Caller | Inner |
|---|---:|---:|---:|
| Grid | I O2 426 ms | O O2 207 ms | O O2 372 ms |
| ripgrep | I O1 6,500 ms | O O1 1,980 ms | I O1 2,648 ms |
| Unicode | I O2 1,231 ms | I O2 565 ms | I O2 572 ms |

These are separate rankings. Switching sources mid-sequence might
invalidate dependencies, so adding these particular winners would
misstate the measured cost. Retaining one choice avoids that problem.

Requiring eight of nine paired rounds to meet the objective kept
the same three overall winners. Original ripgrep at O1 now missed
on clean and caller builds (105.09% and 105.17% at the eighth
observation). The direct improvement enabled cheaper compilation
under this stricter requirement. On the grid, O at O2 after the
inner edit also missed this test.

Two additional checks were made after seeing the data.

* Holding the denominator at **initial** original release throughout
  the edit sequence left every aggregate qualification unchanged.
* Requiring **each case** to meet 105% at its median changed two
  decisions. Only original release passed throughout on the grid.
  The caller's strided scan on I O2 reached 125.2%. In ripgrep
  only D qualified at O1 across every query and copy. Its worst case
  was 101.4%. That saved 12.6% of preparation against original
  release, including replay. Unicode has one job and was unchanged.

### Is the apparent substitution sensitive to placement?

The grid caller edit changed only an error diagnostic. On the
original ThinLTO binary the rectangle routine moved from 0x13a50
to 0x13a60 and the non-tracing stream from 0x19330 to 0x19350.
Their normalised instructions matched. The strided case took 31%
longer than release after that edit. We repeated two comparisons
with 4, 20, 36 and 52 byte linker build IDs, moving each inspected
routine through four positions modulo 64. Within each source,
profile and state the normalised routines matched the unmodified
build at every position.

[Caller interactions](data/placement-effects.csv) ·
[Caller sites](data/placement-sites.csv) ·
[Clean O2 target](data/threshold.csv) · [Clean sites](data/threshold-sites.csv)

| Note bytes | Caller O ThinLTO / release | Caller I interaction O1 → release | Clean O2 on O | Clean O2 on I | Clean O2 on D |
|---|---:|---:|---:|---:|---:|
| Ordinary link | 1.111 | 0.940 | 106.0% | 81.6% | 80.7% |
| 4 | 1.010 | 0.965 | 92.4% | 75.1% | 67.8% |
| 20 | 1.111 | 0.941 | 105.7% | 81.6% | 81.1% |
| 36 | 0.935 | 0.860 | 99.6% | 78.7% | 71.7% |
| 52 | 0.978 | 0.952 | 102.9% | 86.4% | 72.0% |

The last three columns compare with original release at the same
note size. Two results stand out.

1. Borrowing increased the marginal benefit of O1 to release across
   the caller placements. The sign of the ThinLTO interaction
   reversed. Both the original and the improved binaries move, so
   these tests cannot identify which loop or hardware effect caused
   the reversal.
2. Original O2 qualified at three of the four controlled placements.
   Both improved O2 implementations passed at all four. Source work
   bought a wider margin. Whether it was necessary for crossing this
   particular threshold depended on layout. No favourable placement
   was selected for the price comparison.

We discarded a first diagnostic run because copying a different
source tree over a reused Cargo target allowed stale artefacts.
The [diagnostic](placement.py) now clears the target for each
source and profile and checks both routine digests before timing.
The main and O2 build sequences already cleared targets between
cells. The development suites were repeated with fresh targets.
The linked controls add 52 executables outside the priced matrix.
The [caller](data/placement.json) and [clean](data/threshold.json)
observations preserve the ordinary controls too.

## Conclusions

**Source work can make cheaper compilation viable even when extra
compiler work remains valuable.** On this grid the same borrowing
change enabled O2 at the ordinary link and increased the payoff
from raising O1 to release. In Unicode, reducing that payoff at
the O1 to O2 boundary still left O1 too slow. In ripgrep the
compiler savings largely survived the source improvements.

For the primary aggregate objective, one of three applications
crossed a compiler boundary with source changes at the observed
layout. For the per-job objective the one application changed from
grid to ripgrep. The extra derived implementation mattered for
that search workload. Direct integration of identical source could
achieve the same result. This study measured replay overhead and
build cost, leaving the cost of discovering and maintaining the
changes to the evolution studies.

These are three selected programs, two with known past improvements,
on one CPU and toolchain. The most useful next test is to freeze a
per-class service objective on a longer-running application, then
measure only the compiler boundaries near that target across fresh
layouts and workloads. Include independent confirmation of close
decisions and price edits to frequently changed crates. These data
give little reason to pay for ThinLTO on every edit here.
