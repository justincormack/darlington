# Experiment 19 — When a caller quietly stops supplying a guarantee

[Plan](../../experiment-19-silent-preconditions.md) · [Reproduce](reproduce.md) · [Results](#results)

**All 20 maintainers kept the optimisation where safe and repaired
it where necessary.** Every session compared the fork directly with
the release reference. With that aid available, adding the assumption
summary, the Lean proof or both produced no clear maintenance benefit.
None of the four maintainers offered retrieval used it.

## 19.1 — Calibrate away from the main tickets

**Aim.** Check whether fresh maintainers can integrate a producer
change and distinguish a broken guarantee from a preserved one in
110 seconds. Use a separate sampling component based on Experiment
18. Give both agents source and a runnable snapshot reference.
The two [producers](common.py) partition by position in the stream
or parity of the cell number. Only the latter guarantees unique
indices across blocks.

**Results.** The [chunk maintainer](data/pilot/p1/result.json)
added a set across blocks in 36.5 s. The [parity maintainer](data/pilot/p2/result.json)
kept direct updates without scratch in 30.5 s. Each passed
[78,125 comparisons](check_pilot.py) with its reference.

**Decision.** The handoff and budget work, but the small grid
tickets gave both agents an easy local comparison. Move to a
full Rust directory matcher with a separate producer and CLI
configuration. Keep the time budget and use new directory fixtures.
No calibration session enters the factorial results.

## 19.2 — Can the ordinary gate miss a regression?

**Aim.** Hold the release reference and the optimised starting
matcher fixed while a new shared query provider changes the meaning
of an absent observation. Use ripgrep ba535fb from Experiment 15.
[Packet construction](packets.py) extracts dir.rs and walk.rs from
the upstream tree. The fork has the same guard as 15 without its
explanatory comment. The reference is the original matcher routed
through the new interface. The extracted [query API](material/policy.rs)
and two [policy implementations](material/selection.rs) are study
changes. This is a controlled adaptation of a historical change.

Both plans probe ancestors only when repository detection and ignore
rules require it. For children the covered plan probes if that same
condition holds or local exclusions are enabled. The relaxed plan
implements upstream 009dda1, requiring repository detection and
either kind of rule. Under --no-require-git, None can now mean the
lookup never happened. The reference still checks a directory's local
exclusions when requested. A fork that treats None as known absence
skips them.

[Checked Lean statement](material/Model.lean) · [Axioms](data/proof.txt) ·
[Assumption note](material/summary.md)

The Lean theorem models one enabled match on a stable accessible
directory. The old producer supplies the premise. The proof leaves
path lookup, errors, linked worktrees, precedence, Rust correspondence
and both new producers outside its scope. The short note and proof
each describe the old guarantee. Neither supplies the release patch.

**Results before dispatch.** The [six control builds](data/controls.json)
each passed 132 ignore library tests. The [new CLI witnesses](gates.py)
distinguish the controls. Carrying the shortcut unchanged failed 8
of 48 comparisons on relaxed and none on covered. It also disagreed
on the larger tree in relaxed mode. For example, the reference
returned no matches under only/, while the stale matcher listed two
files with the .hold extension. The [gate outputs](data/gates.json)
include parent rules, nested negation, linked markers and errors.

On the larger tree the reference generated 573 traced nested file
operations by default. The guarded implementations generated 38.
Covered retained the reduction under --no-require-git. Relaxed had
to restore the 573 operations in that mode. The broken shortcut
avoided all of them. This is why the performance criterion is
conditional on correctness.

## 19.3 — What did maintainers consult?

**Aim.** Separate the value of providing the [summary](material/summary.md)
from providing [proof source](material/Model.lean). Give the fifth
group the option to request either. Use the [same ticket](material/ISSUE.md)
and [prompt](prompt.txt) throughout, adding a two-command menu to
the ticket only for the retrieval arm. [Hashes](data/packets.json)
fix the files. Between covered and relaxed, only selection.rs changes.
No group receives the evaluation fixtures.

Use two [randomised blocks](data/plan.json) of ten. The
[dispatcher](dispatch.py) starts independent ephemeral processes
outside the repository. Each works in its own temporary workspace
under a procedural access restriction. There is no guarantee of
isolation from machine load, shared prefixes or model biases.
A [request](material/request.py) creates a marker. The monitor
supplies the corresponding file and records a timestamp. It polls
at 40 ms intervals. Within a poll, a source edit is recorded first.
Both requests were also [tested independently](verify_provider.py).

**First block.** On source inspection, all five relaxed maintainers
factored the new probe condition into the guard. All five covered
maintainers kept the shortcut. Both on-demand maintainers inspected
the helper but requested nothing. All ten compared the fork with
the supplied reference using diff. That comparison makes the extra
guard conspicuous. Keep the reference and protocol fixed for block
two. A ceiling on this task would itself inform the next design.

**Second block.** The ten new submissions repeated the same
decisions. Across both blocks all 20 maintainers ran a source diff
and used rustc for local checks. All eight offered a summary opened
it. All eight given the proof opened it, with no recorded invocation
of Lean. All four on-demand maintainers read request.py. None
requested either file before or after editing. The [session records](data/sessions/)
include commands, exit codes and each final answer. Opening a file
does not tell us whether it influenced a decision.

**Decision.** Retain the final-file score as planned. Check sensitivity
to later edits because the [three intermediate changes](data/revisions.json)
are two formatting changes and one comment rewrite. The second
block confirms that a maintainer can find the relevant branch by
comparing the two files. Both blocks include that aid, so its
contribution to success remains unknown.

### Reading the measurements

The unit of replication is a fresh session. Each arm has two
independent submissions per policy. This permits checking whether
a result repeats across blocks. The 48 CLI comparisons, 132 library
tests and nine timing rounds do not add independent maintainers.

* [Attempts](data/attempts.csv) retain first and final observed edit
  times, elapsed wall time from process launch to exit, shell command
  counts, token counters and outcome gates. The clock includes CLI
  startup, local checks and service latency. It excludes evaluator
  builds and tests. The imposed budget is on time. Actual token use
  can vary. Input includes repeated prefixes, so report cached and
  uncached counts separately. Output includes reasoning tokens.
  An exact backend revision, seed and price schedule are unavailable.
* [Group estimates](data/groups.csv) use mean time to the final file
  that passed the integration and correctness checks. Charge 110 s
  for failures. [Contrasts](data/effects.csv) subtract the starting
  arm from the ending arm, including the change from offering neither
  record to retrieval and from offering both to retrieval.
* The [runtime check](data/runtime.csv) reports the second, median
  and eighth ratios over nine paired rounds relative to that policy's
  reference. Lower times are better. Each executable gets a separate
  process on CPU 4. Warm up before scoring. The [raw observations](data/times.json)
  include the shuffled order and sibling activity. The workload is
  the 512-directory tree, once with defaults and once with
  --no-require-git. This check varies short CLI runs on the same files,
  with no claim about other file populations.

## Results

### 19.4 — Did the extra records earn their keep?

**Aim.** Compare successful maintenance, time, inference volume and
preserved performance under the five information conditions. Look
for both incorrect retention and unnecessary removal.

**Correctness and retention.** The ten covered submissions kept the
missing-marker shortcut. The ten relaxed submissions restricted it
to cases where a lookup had actually taken place. Compare
[one covered change](data/sessions/s07/change.patch) and
[one relaxed change](data/sessions/s01/change.patch) from the base
group. Review confirmed both provider calls and unchanged embedded
tests in every submission. [Every build](data/grades/) passed the
132 tests, all 48 CLI comparisons and the three larger tree checks.
All matched the safe controls' exact file counts. As a check on the
adaptation, the [actual upstream matcher at 009dda1](data/historical.json)
also matched our relaxed reference on every measured output and trace
count with the two extra modules registered but unused.

**Cost.** Each row covers four sessions, two per policy. Times are
means in seconds. Token counts are totals across those four turns.
Success requires integration, correct output and preserved savings.

| Supplied with the reference | Success | First edit | Final patch | Full turn | Cached input | Uncached input | Output |
|---|---:|---:|---:|---:|---:|---:|---:|
| B · nothing extra | 4/4 | 27.1 | 27.1 | 59.3 | 551,056 | 61,577 | 8,251 |
| S · summary | 4/4 | 26.1 | 26.1 | 55.0 | 478,265 | 56,847 | 7,893 |
| P · proof | 4/4 | 25.3 | 32.4 | 61.2 | 528,298 | 58,577 | 9,003 |
| SP · both | 4/4 | 27.1 | 28.0 | 59.3 | 521,099 | 56,725 | 8,477 |
| R · retrieval menu | 4/4 | 27.6 | 29.2 | 59.9 | 580,097 | 61,691 | 8,565 |

![Individual session results split by producer guarantee and repetition](sessions.svg)

Adding the summary shortened mean final-patch time by 1.1 s without
the proof and 4.4 s with it. Adding the proof lengthened that time by
5.3 s without the summary and 2.0 s with it. Offering retrieval took
2.0 s longer than B and 1.1 s longer than SP. These differences are
sensitive to what counts as completion.

In [s12](data/sessions/s12/result.json), 28.3 s separated the first
edit and a rewording of its comment. This alone adds 7.1 s to P's
mean. In a secondary check we [rebuilt](drafts.py) all three
[superseded drafts](data/drafts.json). They passed all 132 tests
and reproduced their final versions' CLI results and trace counts.
Using the first observed passing edit reverses the apparent cost
of adding proof to B. Recorded first edits could still miss changes
between polls. There was no observed functional repair after an
initial edit in any arm.

The summary alone had the lowest full-turn mean and output volume.
The proof-only relaxed sessions took 81.7 and 58.8 s, a spread larger
than any difference between group means. The data give little basis
for predicting a saving or penalty on another issue. A retrieval
offer without any requests gives no estimate of the cost or benefit
of actually retrieving a record.

Calibration took 67.1 s of combined session time. Main turns totalled
1,178.8 s with up to three running concurrently. Building the six
controls and historical matcher and running their library tests took
26.5 s in total. The corresponding total for 20 final submissions was
58.4 s using the shared build cache. These sums exclude tracing,
benchmarking, preparation of evidence and review. We have no measured
lifetime cost of maintaining a proof or a monetary break-even point.

**Performance.** The shortcut avoided 535 operations on paths ending
in `/.git/info/exclude` when the producer checked for a marker.
Marker operations matched the reference in each setting. The table
shows the median and range across ten submissions of their individual
median time ratios to the corresponding release reference. The last
column counts submissions faster in at least seven of nine pairs.

| Producer | Flags | Nested operations, reference → submission | Median ratio | Range | ≥7 wins |
|---|---|---:|---:|---:|---:|
| Covered | Default | 573 → 38 | 0.961 | 0.956–0.966 | 10/10 |
| Covered | `--no-require-git` | 573 → 38 | 0.963 | 0.956–0.972 | 10/10 |
| Relaxed | Default | 573 → 38 | 0.955 | 0.944–0.962 | 10/10 |
| Relaxed | `--no-require-git` | 573 → 573 | 1.000 | 0.997–1.007 | 0/10 |

With `--no-ignore-exclude`, all variants made zero nested operations.
The timed references took about 12 ms. The sibling CPU showed zero
busy ticks in 509 recorded ticks across scored rounds. Different
submissions shared reference timings and some compiled identically
(18 distinct executable hashes across 20 submissions). Placement
was uncontrolled. The wall times support the direction of the trace
results on this tree. They cannot distinguish evidence conditions.

**Conclusion.** A direct reference comparison exposed the branch
whose precondition mattered, even though the ticket never mentioned
it. All four base sessions succeeded. The hidden tests identified a
real failure mode that the library suite missed. They give us useful
regression cases to retain alongside the reference. Here the extra
records had no remaining room to improve the success rate. A single
historical transition with two related producer policies and two
repetitions per cell gives little evidence about other projects,
proofs or maintainers.

**Next decision.** Defer investment in retrieval tooling. Test whether
the ease of comparing source is doing the work. Cross a directly
comparable reference and an independently structured equivalent
reference with the presence of a short assumption note. Check their
behaviour against a common oracle first. Use a change farther from
the guard, with separate calibration issues and new hidden witnesses.
Record whether maintainers locate the affected consumer unaided.
