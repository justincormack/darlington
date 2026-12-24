# Experiment 17 — Can source optimisation replace compiler work?

[Plan](../../experiment-17-compiler-effort.md) · [Host](data/host.txt)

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
