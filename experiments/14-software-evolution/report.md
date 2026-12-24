# Experiment 14 — What does keeping an alternative buy?

[Plan](../../experiment-14-software-evolution.md) · [Reproduction and audit](reproduce.md) · [Cumulative results](#145--did-the-extra-work-pay-back)

**The edits paid off at sufficient volume. Keeping separate alternatives
did not improve the outcome here.** Two small ripgrep changes saved
about 4.5% of runtime on the reserved workload across 50 upstream transitions.
The direct and retained branches shipped identical executables at
every step. The retained version prompted fewer reviews but took
longer to set up. Only three upstream changes touched the edited files.
Neither edit needed a repair. The history gave us limited evidence
about how to handle a genuinely invalidated assumption.

## 14.1 — Freeze the comparison

**Aim.** Test whether maintaining runnable alternatives pays for itself
over a fixed slice of ripgrep development. No search for a favourable
window. [Setup](setup.sh) starts at 2ebd768d404952b5412997555b84b6ca2e20f8b8,
100 first-parent steps before the landmark. Commit the [digest](data/history.sha)
of 51 newline-terminated hashes before inspecting changes. A merge is
one transition. Use exported trees with no enclosing Git identity.

**Rehearsal.** On Debian x86-64, Ryzen 7 255, Rust 1.99.1, eight Cargo
jobs, revision zero (14.1.1) built in 7.52 s from a fresh release target.
This first disposable build picked up the enclosing project's revision.
Set GIT_CEILING_DIRECTORIES and rebuilt before use. Workspace library
and test targets excluding grep-pcre2 passed 1,114 with one ignored.
After those tests, a developer build took 0.40 s and appending a newline
to crates/core/main.rs took 0.33 s. Discard that edit. All ten visible
searches returned the expected exit codes, taking 20–24 ms each warm.
The planned window and full build matrix are feasible.

**Freeze.** Use the [Go 1.22.1 partitioner](corpus.py) and
[manifest hashes](data/partitions.json). Deduplicate source contents.
Include identical local exclusion rules in each partition. Use the
[fixed CLI](common.py) with one thread, CPU 4, warm files, output to
/dev/null for timing, captured outputs for checks. Count one each of
matching literal, absent literal, regex counts, dense printing and
glob traversal. Count dense printing five times in the sensitivity mix.
Keep reserve results sealed through revision 50. Rotate build order,
repeat clean builds at 0, 25 and 50. Use nine paired evaluation rounds.

Use the [planned budgets](../../experiment-14-software-evolution.md#workloads-and-budget)
as ceilings. Start clocks on dispatch. Record elapsed session spans,
external waiting and automated checks separately. No user labour
assumed. Token billing and active reasoning time are unavailable.
Both maintainers may automate quiet transitions with a written rule
and escalate exceptions. Limit discretionary machine checks to 15
minutes per branch in setup and 30 minutes per branch in maintenance.
Shared gates and evaluator measurements are separate. For discovery,
require passing tests and at least a 1% median paired bundle saving
with improvement in at least seven of nine development rounds. Compare
integration with the strongest constituent too. No candidate chosen
using future changes. Prefer direct edits if retaining evidence only
adds work.

## 14.2 — Establish the same improvements

**Aim.** Find independently useful edits from revision zero. The
[absent search](data/sample1.json) had 3,992 reads and 3,351 statx
calls, 3,337 unsuccessful. Directory lookup and copying appeared high
in six profiles per case. [Dense output](data/sample3.json) had just
one readlink call. Leave the previous printer and lazy builder patches
alone. Remembering the latter helped direct attention to empty rule sets.

| Candidate | Prediction and risk | Median saving vs upstream | Faster pairs |
|---|---|---:|---:|
| [Pool](patches/pool.patch) | Empty matchers need no scratch. Keep the root. Check every access short-circuits. | 2.04% | 8/9 |
| [Exclude](patches/exclude.patch) | On stable trees a confirmed NotFound for .git rules out .git/info/exclude. Preserve other errors and worktrees. | 2.10% | 8/9 |
| Both | Some avoided allocations overlap | 3.42% | 9/9 |

[Separate trials](data/dev-discovery.json) and [integration](data/dev-both.json)
used five development commands in nine shuffled rounds. Integration
also saved 1.42% over exclude in 8/9 pairs. The training statx count
fell from [3,351](data/o.stat) to [2,798](data/pool-exclude.stat).
These results cannot rule out placement effects.

All four passed the workspace test selection and agreed on the
[13 fixtures](data/fixtures.json), including invalid path bytes,
worktrees, nested rules and I/O errors. Pool initially needed an
explicit function pointer type to compile. The first sampling parser
emitted blank symbol names. Reparse the same files with ip,sym.

**Decision.** Carry both. They touch different functions in the same
crate, which limits generalisation. Exclude merits checking metadata
and caller changes even on a clean merge. Discovery ran from 16:26:41
to 16:29:05 UTC on the host, including scripting and waits. Common
fixtures and syscall checks finished at 16:29:45 during maintainer
setup. No subsequent upstream patch had been opened.

### Two independent maintainers

Two agents started with fresh contexts, the same model, [brief](brief.txt),
offline revision-zero exports and edits. B chose a [direct merge
filter](maintainers/B/policy.py) checking the sole pool access and
scanning changes to related paths. C wrote [reference and property
checks](maintainers/C/policy.py) including reconstruction of the
upstream builder and the meaning of an empty glob set. See the
[B](maintainers/B/rationale.md) and [C](maintainers/C/rationale.md)
predictions. Both retained both edits. C called out source line numbers
in debug logging. We excluded volatile debug and trace locations for
both. The target is CLI behaviour on stable trees, excluding internal
Rust Debug formatting.

Setup used six and fourteen reported shell calls respectively. The
interval from preparation of both workspaces at 16:29:05 until writing
each rationale was about 72 and 162 seconds. These are elapsed proxies,
including waits and excluding any work after writing the file. Each
policy makes independent decisions automatically until it requests
inspection. Later manual reviews go only to the originating agent.
This isolates decision contexts by procedure on a shared machine.
There is no OS-level separation. No future trees or reserve results
were supplied to either agent.

[Revision zero](data/steps/00.json) produced identical B and C source
trees. The [feeder](replay.py) gates each distinct tree once per step
with the workspace tests and CLI comparisons. C points to A for the
reference and checks that export by content. Sharing a gate avoids
duplicate research work. Both methods still incur their own check
costs, and each gets an independent build in the measurement series.

## 14.3 — Replay one change at a time

### The first ten transitions

**Aim.** Observe manual review and automatic checks when upstream
changes an indirect dependency. Changes 2–6 touched file type
definitions in the same crate and required no review.

At [9](data/steps/09.json) upstream made GlobSet::empty a const
function. [B reviewed](data/reviews/09-B.txt) the unchanged empty
representation. C's existing conditions still passed. At
[10](data/steps/10.json) the constructor switched to a peekable
iterator. [B](data/reviews/10-B.txt) checked the length used by
Pool. [C](data/reviews/10-C.txt) checked the empty result needed by
Exclude. Both arguments survived. C's [source check](maintainers/C/10.py)
needed a repair. Three local mutations triggered its new guard.
No shipping change was needed. Both gates passed.

**Conclusion.** Evidence can become stale while the implementation
remains valid. C avoided one manual check but had to maintain a more
specific guard. [Elapsed effort proxies](data/effort.csv) are coarse.
The feeder reran gates on resuming these steps, including one extra
early retry at 10. Final records count one completed gate per distinct
tree. These duplicate evaluator runs are outside branch costs.

### Reformatting and a real behaviour change

**Aim.** Check a clean merge after a language edition change and a
reformat. The tree switched to Rust 2024 at [20](data/steps/20.json).
The 40-file reformat at [25](data/steps/25.json) touched both edited
files. [B](data/reviews/25-B.txt) checked both edits after a broad
keyword match. Only imports changed in the relevant files. C's checks
passed. Both kept the same code. File overlap alone overstated exposure.

At [21](data/steps/21.json) upstream moved the match limit into the
searcher. A separate two-line match with one trailing context line
reproduced a duplicated line on revision zero and a single line on the
newer upstream. Add this [example](semantics.py) to the retrospective
checks of the measured binaries. Compare against that step's upstream.

### Freeze the accounting before opening the reserve

Keep the [build protocol](builds.py) and [runtime protocol](runtime.py)
fixed. Sum the commands within each round and take the median at each
revision. The [cost model](score.py) accumulates seconds. Compare
all 51 deployments and just 0, 5, …, 50. Include developer cache
population at zero once in either case. Quote 2.5% and 97.5% quantiles
of 5,000 paired resamples within revisions. These cover sampling noise
in this replay, with no allowance for a different history or host.

In addition to actual build and runtime seconds, charge automatic
application and checks once per step. Common release measurements,
research gates, feeder operations and restarts are outside branch
costs. Keep shared validation visible. Convert one second of the
elapsed session proxy to 0, 1 or 10 seconds of machine waiting in
illustrative scenarios. Do not add machine costs already included in
discovery spans. A comparison between byte-identical executables gets
zero attributable runtime benefit, irrespective of measured differences.
Include naive crossovers for comparison.

### Full history

[Ordered manifest](data/order.txt) · [153 branch states](data/branches.csv) ·
[204 improvement decisions](data/events.csv) · [Per-step evidence](data/steps/)

**Result.** The last upstream tree was 916415857. Both edits were
active at all 51 states. B integrated once and carried the two files
by three-way merge. C reconstructed both from [patches](patches/)
against each new reference. Every pair of delivered trees had the
same content hash. No textual conflicts, implementation repairs,
retirements, suspensions or upstream absorption. The changes did not
remove the unconditional scratch allocation or redundant nested probe
from upstream. No implementation failure was caught by the public gates.

Only three transitions touched either edited file. At [23](data/steps/23.json)
the ignore builder gained an option for unclosed classes. The matcher
still tests the compiled set. Import order changed at 25. At
[41](data/steps/41.json) a prefix fix for whitelisted hidden files
changed path matching elsewhere in dir.rs. Neither policy requested
manual intervention for 23 or 41. Relevant upstream tests changed
throughout. Each distinct source stream passed 57,356 tests over 51
states, with one ignored per state. These are repeated runs of many
of the same tests. The gate wall totals were 132.66 s upstream and
132.50 s edited, about 265 s of shared validation. Five distinct
lockfiles were used.

| Work beyond discovery | B | C |
|---|---:|---:|
| Setup and review shell calls reported by agents | 13 | 18 |
| Setup elapsed proxy | 72 s | 162 s |
| Revisions requiring agent review | 3 | 1 |
| Review elapsed proxy | 45 s | 38 s |
| Check scripts including interpreter startup | 0.86 s | 1.19 s |
| Application and tree checks | 2.55 s | 2.18 s |

**Conclusion.** C needed fewer reviews, but its 90 s of additional
setup outweighed the approximate 7 s review saving. These rough
proxies depend on dispatch, reporting and the agents'
particular choices. They cannot resolve a small labour difference.
Both wrote automation. The comparison is between these policies,
with a common feeder, rather than all direct and retained approaches.
The records exclude feeder copying and history storage for both.
No elapsed amount is a measured developer salary or agent invoice.
The critical assumptions faced limited stress. No basis for inferring
a typical lifetime from these 50 transitions alone.

## 14.4 — Measure every delivery

**Aim.** Measure actual compiler work and sealed runtime at every
state. Does either representation change the cost of the build a
developer runs or the release they ship? Keep repeated measurement
separate from one build per delivery. [Reproduction](reproduce.md)
includes the [host](data/host.txt), flags and validation boundaries.

A first build-log parser counted only 24 rustc invocations because Cargo crate
descriptions can cross line boundaries. This omitted rg itself.
Stopped at zero, discarded five records and restarted the matrix with
fresh targets. The corrected parser found 39 units at zero. The binary
crate used opt-level=3 and debuginfo=1 in release and incremental
compilation with debuginfo=2 for developer builds. A clean developer
cache cost 4.63/4.44/4.49 s on A/B/C. The first actual change rebuilt
the build script and binary. At zero the two edited releases matched
byte for byte on both builds. This supports using cross-arm differences
as a noise check when the same identity holds later.

The individual development gains are small enough that physical
placement could matter. Before timing the reserve, schedule [two
extra link layouts](placement.py) for each of the same checkpoints
after the primary series. Relink the two distinct sources with 4- and
52-byte build IDs as in Experiment 12. Check the address of
GitignoreBuilder::build and retime alongside the originals. No
selection by performance and no charge for these research repetitions.

### Compilation results

One developer build per state in the evolving cache, one independent
clean release build per state. The totals include initial population.
The nine additional clean builds are diagnostics only.

| Arm | Dev wall s | Dev CPU s | Median dev change s | Clean wall s | Clean CPU s | Median clean change s |
|---|---:|---:|---:|---:|---:|---:|
| Upstream A | 45.34 | 119.16 | 0.510 | 388.22 | 2,586.90 | 7.605 |
| Direct B | 45.13 | 117.71 | 0.511 | 387.87 | 2,586.01 | 7.612 |
| Alternatives C | 45.20 | 117.43 | 0.507 | 387.96 | 2,585.34 | 7.614 |

[315 builds](data/compile.csv) · [Summary](data/build-summary.csv) ·
[Raw records](data/builds/) · [Repeats](data/repeat-builds.csv) ·
[Sensitivity](data/build-sensitivity.csv)

**Build cost followed the upstream change.** On A, the Rust 2024
transition at 20 rebuilt ten units in 2.11 s. The lockfile update at
29 rebuilt 26 in 4.31 s. No transition was free of rustc work. Even
the README edits at 13 and 14 recompiled rg. Each developer stream
spent about 5.5 s on 15 transitions that reproduced the preceding
executable byte for byte. Each release stream produced 37 distinct
executables. Fourteen transitions reproduced the previous release,
at a combined clean cost of about 106 s per arm.

**No detectable compilation saving.** The edited releases were
identical across B and C in all 51 comparisons. All nine repeated
clean builds also reproduced the original hash. The total C minus B
clean difference of +0.09 s is smaller than a single paired repeat
swing of 0.147 s. Applying the largest observed paired swing with
one sign to every delivery gives a sensitivity range of −7.39 to
+7.57 s for that difference. This deliberately conservative scenario
is not a confidence interval. The incremental series has no repeats.
The references were kept outside the shipping build. The extra work
of keeping them usable belongs in the maintenance ledger.

### Held-out searches

The primary bundle runs five commands once each, in order. Search
2,088 Go files before exclusions on a warm filesystem with one thread.
Use a matching literal, an absent literal, a regex count, dense output
without paths or numbers, then a glob-restricted traversal. The
[commands and partition rule](corpus.py) were fixed before discovery.
All arms at a revision use the same directory. Compare exact exit
status and both output streams before timing. Include process startup
and redirect timed stdout to /dev/null. Sum command times within a
round, take each revision's median of nine, then add those 51 medians.

| Delivery | Seconds for one bundle per state | Saving vs A | Paired resampling interval for saved seconds |
|---|---:|---:|---:|
| A upstream | 5.284 | — | — |
| B direct | 5.048 | 4.46% | 0.226–0.243 |
| C retained | 5.046 | 4.50% | 0.229–0.244 |

[Raw rounds and output hashes](data/runtime/) · [Individual commands](data/cases.csv) ·
[Paired ratios](data/ratios.csv) · [Aggregate comparison](data/comparison.csv) ·
[Sibling observations](data/siblings.csv)

**A small saving survived the entire history.** The eighth ordered
edited/upstream ratio was below one in all 51 sets of nine pairs for
both B and C. The median across states of each command's paired B/A
ratio ranged from 0.951 to 0.958. Both methods beat upstream on the
output-heavy weighting too, by about 4.6%. This second weighting
uses the same raw samples. It is a sensitivity calculation, not a
second reserve. The sibling was busy for 45 of 14,446 ticks. No
round was discarded.

C measured 0.00184 s faster than B over the full primary history.
The paired interval for saved seconds was −0.00517 to +0.01038.
Identical executables make this a useful direct measure of noise.
C won 25 of 51 paired medians. We assign zero saving between them.

**Correctness.** All 510 edited command comparisons with the
255 current upstream outputs matched.
No invalid deliveries, fallback, or missing steps. The five searches
did not themselves distinguish the upstream revisions. The independent
[multiline example](data/semantics.json) did. All three executables
printed the trailing context line twice through 20 and once from 21
onwards. A fixed oracle from zero would have rejected 30 correct
later states per edited branch. Tests establish agreement on these
inputs, without proving general equivalence.

### What changed with the link layout?

The [build-ID controls](data/placement.csv) reproduced the saving.
They failed to vary the low six address bits of the inspected builder
on either source. At step 25 the shorter note moved it back by 64
bytes. At 0 and 50 even the full addresses stayed the same. The
[raw timings](data/placement/) are useful as repeats only. Use a
supplementary [explicit section offset](offset.py) instead and check
the actual function address before accepting each measurement.

The [supplementary runs](data/offset.csv) moved the builder by exactly
16 and 48 bytes on both sources at 0, 25 and 50. All nine median
edited/upstream ratios, including default placement at each checkpoint,
were between 0.944 and 0.959. All eighth ratios stayed below one.
All [checked outputs](data/offset/) agreed. The gain survived these
shifts. This control changes the linked layout more broadly and cannot
isolate the contribution of any one function.

## 14.5 — Did the extra work pay back?

**Aim.** Compare cumulative time saved with the work required to
obtain it. The [scenario table](data/payback.csv) uses AB for B over
A, AC for C over A and BC for C over B. The [history](data/progress.csv)
keeps each cost separate. All counts below are bundles **per deployed
revision**, rounded up. Five searches make one primary bundle. The
printing scenario gives the fourth search five times its original
weight, for nine searches per bundle.

| Scenario | Direct vs upstream | Retained vs upstream | Retained vs direct |
|---|---:|---:|---|
| Every step, one second per elapsed second | 1,120 | 1,461 | No payback |
| Every fifth step, same price | 5,386 | 7,106 | No payback |
| Every step, ten seconds per elapsed second | 11,087 | 14,496 | No payback |
| Every step, printing mix, one for one | 612 | 803 | No payback |

![Cumulative savings with and without setup, maintenance and builds](cumulative.svg)

**How to read the crossover.** At equal prices, B spent 144 shared
discovery seconds, 72 setup and 45 review seconds, plus 3.41 automatic
seconds and a measured 0.56 s build saving. That comes to 263.85 s.
At 1,000 primary bundles per revision, B recovered about 236 s and C
238 s. Neither broke even. At 2,000, B crossed at transition 28 and
C at 38. Both stayed ahead thereafter. At 1,000 with heavier printing,
the estimated net gains were 168 and 86 s. Deployment frequency and
the number of commands matter even when the implementation survives.

**C versus B.** The edited executables delivered the same computation.
C reduced reviews from three to one, but required extra setup and one
change to its evidence. The approximate 83 s additional effort had no
incremental runtime saving to repay it. Giving the 1.84 ms measured
difference causal credit would manufacture a crossover near 45,000
bundles per revision. With zero charge for agent sessions, the methods
were practically tied. The automatic and build deltas between B and C
were much smaller than the repeat sensitivity. The tables are scenarios
for this machine. Human labour, token counts and monetary cost were
unobserved. None of these rates estimates a real deployment.

## Decision and next test

**Keep these two edits directly**, with their tests, stable-tree
assumption and short notes about why the fast paths work. The savings
accumulated across real changes. The extra machinery for maintaining
an executable alternative did not recover its cost here. Both methods
benefited from a current upstream oracle and the common harness.

The study did not exercise a required switch or a semantic conflict
in either edited function. The two small patches were coupled through
the same crate. The result leaves open whether retaining an alternative
helps when an assumption actually fails. For the next trial, freeze
an independent history and a conditional implementation whose caller
can legitimately stop establishing its precondition. Record the cost
of detecting that change and of safely reverting or reselecting. Keep
the present window closed. Reuse the simple ledger and differential
checks before investing in a general maintenance system.
