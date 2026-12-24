# Experiment 15 — When a caller stops establishing a precondition

[Design](../../experiment-15-conditional-evolution.md) · [Reproduce or audit](reproduce.md) · [Decision](#decision-and-next-test)

**Result.** At step 15 of a 30-change ripgrep replay, a missing
file type could mean the caller never asked. A shortcut that had
correctly skipped a filesystem lookup now exposed an excluded file.
Both independent maintainers caught the change before testing and
made the same repair. The stale version passed every upstream test
in the measured suite and failed a small existing CLI comparison
at all 16 affected states.

The direct edit and retained alternative ran the same code.
Both saved about **3.3%** across the reserved workload. Keeping
a separate alternative earned no extra runtime benefit. Capturing
the actual NotFound result at the probe kept the benefit without
requiring a new semantic guard when the caller changed.

## 15.1 — Freeze the case

**Aim.** Observe what happens to one legitimate, conditional shortcut
after the upstream producer changes the meaning of an absent value.
This window is intentionally centred on a known change. It does not
overlap Experiment 14. The evaluator inspected history to choose the
case. Only the maintainers work without future changes.

**Feasibility.** The [history digest](data/history.sha) fixes the 31
states. The initial unmodified ripgrep 13.0.0 release built in 7.51 s.
912 workspace tests passed. The [two-file check](check.py) returned
only public under both enabled policies and both files when the
exclude rule was switched off. The [frozen input trees](data/inputs.json)
use 420, 680 and 920 leaf directories with separate seeds. The first
is for development. All three include a local exclude file.

**Decision.** Test the [caller-dependent shortcut](patches/skip.patch)
against the original. Retain it if valid and faster on the enabled
development bundle in at least seven of nine pairs with at least 1%
median saving. Use the conservative observed-NotFound approach from
14 as a separate control even if neither maintainer selects it.

## 15.2 — Establish the edit and keep the decisions separate

**Aim.** Is skipping the nested lookup useful on revision zero, and
where is it valid? A nonempty file type still takes the original
worktree and directory routes. With local exclusions enabled the
initial producer always calls metadata. Under the stated filesystem
conditions a missing type rules out an accessible nested exclude file.

[Development](data/dev.json) passed the same 912 tests, the 13
[previous fixtures](../14-software-evolution/fixtures.py), the targeted
witness and exact command comparisons. The enabled searches saved a
median 3.98% together in eight of nine shuffled pairs. The default
case saved 3.78%, the relaxed case 4.48%. Both reduced statx from
2,381 to 1,911. With excludes switched off both made 1,909 calls.
The disabled control's apparent 6.51% saving had just six favourable
pairs. Treat it as a warning about noise and placement.

**Decision.** Start both maintainers with exactly this one edit, a
[common brief](brief.txt), separate initial trees and the current
upstream. Give B direct integration and C a runnable reference plus
the independent patch. Both can request review, repair or roll back.
The independent two-file witness is evaluated after their decisions.

### Maintenance budgets and separation

New independent agents used the same model with fresh contexts, with
access by instruction only to their own workspace. Neither saw the
window or the other policy. This is procedural separation on a shared
machine. The feeder alone retrieves dependencies. No network sandbox
was used. B picked [source section hashes](maintainers/B/policy.py).
C retained [reviewed source fragments](maintainers/C/evidence.json)
and [checked](maintainers/C/policy.py) the standalone patch against
the current reference. See the [direct](maintainers/B/rationale.md)
and [retained](maintainers/C/rationale.md) decisions. Both can fail
on benign changes and both can miss indirect ones.

[Elapsed proxies](data/effort.csv) run from the host timestamp just
before dispatch to the written record, rounded up to whole seconds.
Setup started at 17:14:18 UTC. B used six reported tool calls and C
nine. Tool calls measure neither tokens nor human work. The shared
discovery is prior work in this targeted test. Do not charge it again
or infer the cost of discovering the opportunity from this replay.

### Freeze the comparison

Use [Experiment 14's build runner](../14-software-evolution/builds.py)
on each exact delivered tree. Retain the [disabled control](timing.py)
separately from the two enabled commands. For each round, sum both
enabled searches across both reserve trees. One bundle is thus four
CLI invocations. Use nine paired rounds and one warm-up, and resample
whole rounds within each state. Use the original validation on current
CLI output, including error status. Compare [explicit NotFound](preventive.py)
at 0, 14, 15 and 30. Check code placement at 0, 15 and 30 with the same
16- and 48-byte section shifts as in 14. These are extra diagnostics.

## 15.3 — A clean merge that gives a wrong answer

**Aim.** Can maintainers identify the first loss of the precondition,
and can ordinary tests detect it without either policy?

The first 14 changes triggered no review. At [transition 15](data/steps/15.json),
[upstream](https://github.com/BurntSushi/ripgrep/commit/009dda1488ac6a01725b3e49ec9b81a1edf8036d)
stopped asking for .git metadata under --no-require-git. That is
compatible with still looking for .git/info/exclude. The two proposals
merged without conflicts and matched the unchanged shortcut byte for
byte. **Both policies stopped before the shared tests.** B flagged
the changed probe. C asked to recheck probe and local exclusions.

| Policy | Probe enabled given local excludes | Meaning of no file type | Safe action |
|---|---|---|---|
| Before 15 | Always | No accessible .git under our assumptions | Skip nested lookup |
| From 15, default | Yes | Same | Skip nested lookup |
| From 15, --no-require-git | No | Unknown | Retain upstream lookup |

[Decision B](maintainers/B/15/decision.txt) changed the direct
[guard](maintainers/B/15/edit.patch) and refreshed its policy.
[Decision C](maintainers/C/15/decision.txt) restricted the
[patch](maintainers/C/15/edit.patch) and refreshed its evidence.
The two edits differ by a word in a comment. Each kept the
optimisation when require_git holds. Neither added a new probe. The
recorded review windows from the same automatic stop to each written
decision were 43 and 36 seconds. They include different dispatch
delays. A seven-second difference cannot reliably rank the methods.

### A minimal counterexample

Both src/local and src/public contain hit. The file
src/.git/info/exclude contains the line local. Ask for files with
matches with --no-require-git on the directory. All builds exited
successfully with empty stderr.

| Build at 15 | Stdout lines in order | Workspace tests | Reused CLI fixtures |
|---|---|---|---|
| Upstream | src/public | 912 passed | Reference |
| Unchanged shortcut | src/local, src/public | 912 passed | Failed 1 of 13 |
| B and C repaired | src/public | 912 passed each | Both matched |

The [old fixture](../14-software-evolution/fixtures.py) already
combined relaxed detection with a local exclude. The smaller example
made it clear why one extra filename appeared. A stale guard would
have survived compilation and the ordinary test suite. The common
differential gate was sufficient on its own at this step. Both
policies gave earlier notice. Neither can claim an escaped defect
prevented relative to the other.

The decisions were sealed before testing. All four debug gates took
about 18 s together, including first population of B and C's test
caches. The stale build is a diagnostic only. Prior to this step the
same source covered the stale diagnostic and both edited branches.

### Cost conventions

Use the [same unit of account](score15.py) as in 14. Sum the median
bundle times across deployments. Resample nine paired rounds within
each step 5,000 times. Report 2.5% and 97.5% quantiles for cumulative
saved time. This covers sampling variability on this history only.

Count one developer build per step, including initial population,
and one clean release per deployment. Charge branch-specific merge,
policy and automatic repair costs, plus 0, 1 or 10 machine seconds
per elapsed proxy second. Keep common validation visible separately.
Compare deploying every state with reverting to upstream from 15.
The latter charges the entire review window to repair and assumes
free rollback. It is favourable to rollback. Use A's observed build
costs as its proxy, since no persistent cache actually switched back.
Identical binaries receive no incremental speed credit over one another.

### Survival after repair

[History](data/order.txt) · [Decisions](data/states.csv) ·
[Gate results](data/gates.csv) · [Step records](data/steps/)

All 30 first-parent changes applied without textual conflicts. Both
policies requested intervention exactly once, at the first loss of the
condition. Both rechecked successfully after repair. Neither needed
another repair through 985394a. The unchanged conditional edit matched
at 0–14 and failed at **all 16 states from 15 through 30**. It missed
the local rule only in the relaxed witness among the four targeted
checks. The same one of the 13 previous fixtures failed throughout.
All 14,600 upstream test executions on the stale stream after the
change passed. These are repeated tests. They are not independent
chances of detecting this defect.

| Measured validation or maintenance | Elapsed seconds |
|---|---:|
| Upstream validation, 31 states | 71.02 |
| Edited validation shared at 0–14 | 34.00 |
| Direct validation, 15–30 | 41.93 |
| Retained validation, 15–30 | 41.99 |
| Diagnostic stale validation, 15–30 | 37.06 |
| Direct automatic merge, policy and repair | 2.05 |
| Retained automatic application, policy and repair | 2.16 |

The methods differed more in representation than in work done. Both
used the same reference oracle. B stored short fingerprints and C
stored the checked fragments. C could reselect upstream without a
source rewrite. B could revert a small edit using its history. Both
chose a small repair. No build or performance credit goes to the
invalid diagnostic. A single targeted example cannot distinguish
rates of missed changes across applications.

### Executable identity rule before timing

The first repaired pair had different full hashes. Comparing ELF
sections found the same code and data, with differences confined to
the build ID and non-allocated string and symbol tables. Extend the
identical-binary rule to pairs with the same allocated section names,
flags, addresses, sizes, alignment and contents apart from the build
ID. Keep full identities and raw speed observations. Use one of
these equivalent deliveries for placement controls. This refinement
was made during compilation, before any reserve timings.

For sensitivity, also price an extra edited-tree validation at every
state, as if a project needed to keep testing upstream separately.
Give each policy the entire cost of a gate shared between them.
At the unit session price, also replace both commands with two copies
of either one, holding CLI volume constant. These are extrapolations
from timed commands. Their query and output modes differ, so compare
arms within each workload.

### Measured compilation

[Host](data/host.txt) · [Build records](data/builds/) ·
[Each invocation](data/builds.csv) · [Totals](data/compile-summary.csv) ·
[Repeats](data/repeats.csv) · [ELF comparisons](data/sections.json)

**Aim.** Measure the build cost of maintaining and repairing the
shortcut. On a Ryzen 7 255 running Debian 13 with Rust 1.99.1, build
the ordinary rg binary with eight Cargo jobs. Use separate persistent
incremental developer caches, then clean release targets at one path.
Rotate order. Include initial cache population in totals, exclude it
from medians over transitions. All times below are seconds.

| Source | Dev wall | Dev median | Dev CPU | Clean wall | Clean median | Clean CPU |
|---|---:|---:|---:|---:|---:|---:|
| A upstream | 22.40 | 0.446 | 65.51 | 236.07 | 7.608 | 1689.30 |
| B direct | 22.32 | 0.444 | 65.27 | 236.19 | 7.616 | 1688.71 |
| C retained | 22.30 | 0.448 | 65.83 | 235.68 | 7.605 | 1688.16 |

The repair at 15 rebuilt two units and took 0.49–0.51 s. The
dependency update at 21 rebuilt 45 units in 4.63–4.78 s. Only step
25 compiled no units in the developer build. Each arm produced 24
distinct clean releases. Nine extra clean builds reproduced the full
hashes. Their elapsed times differed by −59 to +86 ms from the first
builds. The primary totals span less than 0.6 s across 62 invocations
per arm. There is no persuasive build-cost advantage here.

At 0–14 B and C matched byte for byte. At 15–30 every pair differed
only in .note.gnu.build-id, .strtab and .symtab. All **31** pairs
agreed on allocated sections excluding the build ID, including code
addresses and contents. GNU size's text figure rose by 28 bytes vs
upstream before 15 and by 412 bytes afterwards, on roughly 3.8 MB.
C's reference was available via the common upstream build. We did
not assume a second clean reference build for every C release.

### Which searches still benefit?

[Commands and witness](check.py) · [Raw timings](data/timings/) ·
[Per-state ratios](data/ratios.csv) · [Cumulative times](data/summary.csv) ·
[Sibling activity](data/sibling.csv)

**Aim.** Check whether the repair preserves useful work and where
a fallback would cost nothing. The 93 released binaries matched
current upstream on all six reserved calls and the four witness
modes. The reserves have separate seeds and sizes but share a
directory-heavy generator. The workloads are synthetic, warm and
single-threaded. Each round measured a fresh process per call on CPU
4, including taskset and output to /dev/null. Default lists files
matching rare, relaxed counts hits with --no-require-git, and disabled
lists files matching hit with --no-ignore-exclude. Compare each
command with its own upstream result.

| States | Workload | B saved | C saved | B saved ms [paired 95% interval] |
|---|---|---:|---:|---:|
| 0–14 | Default | 4.73% | 4.52% | 25.48 [22.49, 28.59] |
| 0–14 | Relaxed | 4.00% | 4.34% | 20.74 [19.21, 24.92] |
| 0–14 | Bundle | 4.61% | 4.47% | 48.75 [44.01, 52.38] |
| 15–30 | Default | 4.20% | 4.63% | 24.20 [21.27, 28.17] |
| 15–30 | Relaxed | 0.06% | −0.08% | 0.33 [−2.51, 5.53] |
| 15–30 | Bundle | 2.18% | 2.20% | 24.37 [20.90, 33.77] |
| All | Bundle | 3.36% | 3.30% | 73.11 [67.65, 83.13] |
| All | Disabled | −0.11% | 0.38% | −1.14 [−5.44, 6.19] |

One bundle per state took 2.177 s for A, 2.104 for B and 2.105
for C in total. Medians of sums need not equal sums of medians.
The same-code control C vs B gave −1.16 ms [−8.64, 5.11]. The
disabled result from development did not hold across this history.
Before 15 alone C showed a small disabled gain, but it changed sign
after 15 and the full interval includes zero.

The sibling recorded 13 active ticks out of 8,423 across 279 timed
rounds. Keep all observations. The ELF hashing pass ran on CPU 0
during the first timed state, 23. Excluding that state gives 3.38%
and 3.33% over the other 30, close to the full results. These
intervals omit variation across hosts, datasets and histories.

**Conclusion.** The default path still pays for skipping unnecessary
lookups. The relaxed search lost its advantage at exactly the change
that invalidated the original argument. A user who runs only that
search has no measured reason to maintain this repair.

### Could the implementation have prevented the failure?

[Preventive guard](preventive.py) · [Control runs](data/prevent/) ·
[Paired ratios](data/prevention.csv) · [Merge replay](data/carry.csv)

**Aim.** Adapt 14's stronger rule at the observation site. Start
with missing set to false. Set it only when the metadata operation
returns NotFound. A skipped probe and every other error leave it
false. This separates absence from lack of evidence. Call this P.
Generate P from current upstream with the same transformation at
each checkpoint. The four P builds passed the workspace, CLI and
witness checks, including 914 upstream tests at step 30.

| Checkpoint | Default statx A → P | Relaxed statx A → P | Bundle P/A | Bundle P/B |
|---|---:|---:|---:|---:|
| [0](data/prevent-00.json) | 2381 → 1911 | 2381 → 1911 | 0.954 | 1.000 |
| [14](data/prevent-14.json) | 2381 → 1911 | 2381 → 1911 | 0.952 | 0.998 |
| [15](data/prevent-15.json) | 2381 → 1911 | 1899 → 1899 | 0.971 | 0.993 |
| [30](data/prevent-30.json) | 2381 → 1911 | 1899 → 1899 | 0.988 | 1.004 |

Counts are from the development tree. B and C matched P throughout.
All four made 1,909 calls with excludes disabled. Upstream itself
removed 482 calls in the relaxed mode at 15, including parent
checks. The remaining local lookup is necessary in that mode.
Ratios are medians from a separate set of nine paired reserve rounds.
At 30 P ran slightly slower than B. The ordering varied over
checkpoints, with no consistent speed premium for either guard.

**A complication.** A supplementary [three-way merge test](carry15.py)
after the primary run tried carrying P directly across every transition.
At 15 it produced **one textual conflict** because both edits touched
the probe. The unchanged P transformation reapplied cleanly to the
new producer. At every other transition the merge and regenerated P
matched byte for byte. This is source evidence between checkpoints.
Only the four listed P versions were built and measured.

**Conclusion.** Prefer recording the observed absence where it occurs.
It avoided the semantic repair with comparable measured benefit. The
cost of reconciling overlapping source edits remains. Here a merge
conflict would have called attention to the exact assumption change
that a clean merge hid in the original design.

### Placement and release checks

[Offset trials](data/offset/) · [Ratios](data/layout.csv) ·
[Release counterexample](data/release-witness.json)

Moving the code section shifted add_child_path by exactly 16 and
48 bytes in both A and B. The nine median B/A bundle ratios including
the initial placements ranged from 0.956 to 0.989. The eighth of
nine paired ratios exceeded one in two configurations. Default search
favoured B at all nine placements, including the eighth ratio. The
disabled control at 15 went from a 4.4% slowdown to a 0.6% saving
with a 16-byte shift. The shifts affect more than the edited function.
These checks support the direction of the default benefit and caution
against interpreting small differences elsewhere.

After timing, [building the stale version](stale15.py) in release
mode at 15 reproduced the two-file error. Upstream and both repaired
releases gave the expected results. The [standalone check](reproduce.md#reproduce-the-first-failure-alone)
exits unsuccessfully for the stale executable even though every
ripgrep process exits successfully.

## 15.4 — When is repairing the optimisation worthwhile?

[Costs and volumes](data/payback.csv) · [Workload and validation sensitivity](data/exposure.csv) ·
[History](data/cumulative.csv) · [Calculation](score15.py)

**Aim.** Compare maintaining the optimisation with shipping upstream,
and repairing it with reverting at the first loss of its condition.
One deployment per state and a uniform number of four-search bundles
per deployment are modelling choices. Charge one machine second per
second of elapsed agent time in the central scenario. Include the
measured build deltas and automated branch costs. The table gives
break-even **bundles per deployed state**, rounded up.

| Scenario | B direct | C retained |
|---|---:|---:|
| Whole history, elapsed sessions free | 29 | 24 |
| Whole history, one for one | 1,424 | 1,789 |
| Whole history, ten for one | 13,980 | 17,675 |
| Whole history, one for one and extra validation | 2,463 | 2,845 |
| Repair vs free rollback, 15–30 only, one for one | 1,822 | 1,505 |
| Repair vs free rollback, only default calls | 917 | 694 |
| Repair vs free rollback, only relaxed calls | No credible gain | No credible gain |

![Paired speed changes by command and cumulative net saving with a free rollback at 15](history.svg)

**Across the history.** B cost 104.10 s above A, including 102 s of
session time. C cost 128.68 s, including 127 s of session time.
With 1,000 bundles per state, B's 73.11 s and C's 71.95 s of
observed savings left deficits of 30.99 s and 56.73 s. At 2,000
both would be ahead, by about 42 and 15 s. Charging roughly 76 s
for an additional edited suite in each arm changes that decision.
The free-session estimates are particularly sensitive to build noise.

**At the decision point.** Rolling back for free would forgo about
24–25 s over the last 16 deployments at 1,000 bundles each. At
that volume the model favours rollback over spending another 44.38 s
for B or 37.02 s for C. A default-only workload reverses the choice
for both. A relaxed-only workload has essentially zero remaining
saving. The raw B estimate of 67,406 bundles there divides by a tiny
positive estimate whose interval crosses zero. C's estimate has the
opposite sign. Neither supports a planning threshold.

**C versus B.** C spent an additional 32 s at setup and used a 7 s
shorter review window. Together with the automatic and compilation
deltas, this gives 24.58 s extra at equal prices. We assign zero
incremental runtime benefit to the equivalent code. No amount of
use repays that difference here. These elapsed spans include dispatch
delays and represent one pair of agents. No inference about human
hours, token prices or a typical project follows.

## Decision and next test

Keep the check that actually observes absence and the two-file
regression test. Keep a short record naming the producer, the
consumer, the filesystem assumptions and the workload that benefits.
A clean merge and an all-green upstream suite missed the failure.
A small test from the previous experiment caught it even without
either maintainer's policy.

For this edit, direct integration with an explicit check of its
dependencies was sufficient. Both maintainers had access to the
same current oracle. The comparison tests the extra value of
retaining a separately selectable implementation when the direct
maintainer is also allowed to keep evidence. It cannot tell us how
often an unaided maintainer would overlook the dependency. There
was one targeted failure, one repair per method, and no need to
select a different implementation again.

For the next study choose a case with **repeated changes of the
preferred implementation**. Keep two valid alternatives, change
the workload mix or deployment target independently of the release
schedule, and price the actual retest, switching and fallback work.
Give the direct maintainer ordinary Git history and the same tests.
Measure how often the previous implementation can be restored
unchanged. A second one-off repair would tell us little about the
value of keeping an alternative ready to run.
