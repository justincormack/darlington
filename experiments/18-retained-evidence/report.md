# Experiment 18 — What is retained evidence worth?

[Plan](../../experiment-18-retained-evidence.md) · [Reproduce](reproduce.md) ·
[Results](#184--what-improved) · [Recommendations](#what-is-worth-retaining)

**All 32 fresh maintainers delivered correct patches under the hidden
tests.** More evidence yielded no consistent time saving. Compared
with the reference-only group, the group also given property notes
and proofs consumed 52% more uncached input tokens. The most
interesting tradeoff occurred within the full-history group. One
maintainer delivered a known alternative twice as quickly as the
other, but its code took 48–71% longer to run across placements.

This is a pilot on one Rust component with two repetitions per task
and condition. It measures the costs of presenting and using evidence
more clearly than it measures errors prevented by that evidence.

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

### What is measured

Each [fresh CLI process](dispatch.py) runs in an opaque temporary
workspace, outside the repository. The [host record](data/host.txt)
identifies the CLI and toolchains. Use a separate process group per
session and stop it at 110 s. Run at most three at once, completing
the first block before the second. Session time includes CLI startup,
service latency, inference and any tool use. This is wall time under
the observed service conditions.

Poll the Rust file every 50 ms. Score the time until its final
submitted content appears if it passes the hidden checks. Also
measure the whole turn, including tests and the final answer.
A later passing submission might have had an earlier passing draft.
We cannot reconstruct unobserved edits between polls. Count the
number of observed versions and lines added plus removed from the
initial module, including comments. These describe rework. Only an
identified redundant operation, repeated edit or other concrete
waste warrants a conclusion about unnecessary work.

Preserve cumulative input, cached input and output counts separately.
Input can be counted repeatedly across tool calls. Comparing total
input alone would obscure the large cached prefix. Use output once,
including any reasoning tokens. No account price schedule or exact
backend revision is available in the event stream.

### Validation boundaries

[Grading](evaluate.py) compiles the final submission into the same
standalone Rust harness as its controls. It tests 22,817 uniform
cases, 22,820 correction cases or 1,657 distinct-only cases per
applicable submission. This includes all sequences of up to five
IDs over zero to four cells plus a sentinel, restricted to the
producer's contract. It also checks a maximum-width invalid ID.
An independent [supplement](extra.rs), prompted by the appearance
of packed bitsets in early submissions, checks grids near word and
index boundaries from 7 to 65,537 cells. Keep that result separate
from the frozen acceptance decision. The timed workloads check final
digests as a further backstop.

## 18.3 — Independent submissions

**Aim.** Observe which implementation a maintainer chooses with
each information bundle and which evidence is actually consulted.
Freeze all submissions before providing any acceptance results.

**First block.** All 16 [sessions](data/sessions/) finished in
30–73 seconds. Three implementation families emerged beyond the
full snapshot and original marks. Several maintainers staged only
addressed values before writing. Others processed corrected readings
backwards with packed marks. Dense alternatives marked IDs first,
then visited cells in memory order. All four dense maintainers timed
alternatives locally, including the one given historical timings.

**Decision.** Keep the original controls for the second block.
A replacement may beat both. Review source changes before timing
so a second implementation using marks is not mistaken for retention
of the original random update loop.

### What the repairs do

* [Staging](data/sessions/s07/update.rs) reads just the addressed
  starting cells and stores proposed values in a temporary vector.
  Replaying in order gives priority to the final reading even after
  an earlier saturated result. An invalid suffix must be discovered
  before the first store to the grid.
* [Reverse traversal](data/sessions/s01/update.rs) validates, then
  processes the final reading for each cell first. Packed marks
  prevent earlier visits from replacing it. This keeps the first
  visit idea with a different traversal. The old forward proof alone
  does not establish correctness of this change.
* [Distinct IDs](data/sessions/s03/update.rs) remove the reason to
  track visits but still allow invalid positions. Validation must
  remain. Computing a new cell value from its current value is sound
  because the caller guarantees it has not been written.
* [Dense marking](data/sessions/s06/update.rs) makes validation
  produce the set of positions. A sequential scan adds either the
  amount or zero. It can store unvisited cells, legal because the
  write trace is private. Another [alternative](data/sessions/s08/update.rs)
  visits only set bits by repeatedly clearing the lowest one.

**Second block.** The [32 distinct thread hashes](data/threads.json)
cover two complete blocks. Every session finished within budget,
with one through three observed versions. No supporting file changed.
The recorded commands show no access to sibling directories, hidden
tests or the repository. Commands with no exit status included
cleanup attempts. Some temporary commands also failed because the
host offers python3 rather than python. Full-turn times and tokens
include these costs. The workspace runner discarded temporary files.

### Which evidence was opened?

[Command summary](data/activity.csv) · [Reviewed strategies](data/decisions.csv)

All 24 maintainers offered the reference opened it. All 16 offered
property notes and all eight offered history opened those files.
Ten of 16 read some Lean source, six in C and four in D. None ran
Lake. The other six could use the summary without opening the proof.
Opening evidence does not establish that it changed a decision.
These counts use successful command strings and manual inspection.
We did not inspect private reasoning.

Thirteen maintainers wrote local timings using Instant, six for
sparse and seven for dense traffic. That includes three of the four
D sessions on those tasks. History seldom displaced fresh measurement.

## 18.4 — What improved?

**Aim.** Compare time to a correct file, inference use, unnecessary
work and performance on identical reserved workloads. Keep the two
repetitions visible. A lower time is better within each issue.

![Both sessions per issue and information condition](evidence.svg)

### Acceptance, effort and rework

[All attempts](data/attempts.csv) · [Group totals](data/groups.csv) ·
[Hidden checks](data/checks.json) · [Boundary checks](data/extra.json)

All **32 of 32** final submissions passed, including 560,888 frozen
test cases across submissions. All separately passed the boundary
checks. No maintainer incorrectly kept first-in-order handling of
nonidentical corrections. None retained duplicate bookkeeping under
the distinct-ID guarantee. No agent timed out. The issues explicitly
provided the changed contracts. There was no test of independently
discovering a silent producer change here.

Times are seconds. First is median time to the first observed file
that passed, including recovered drafts. Final is the mean time to
the submitted file, with failures charged 110 s. Turn is median
elapsed time including checks and the final answer. Token counts
are totals over eight sessions per group.

| Available evidence | Passed | First | Final | Turn | Cached input | Uncached input | Output |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · source and tests | 8/8 | 21.5 | 25.6 | 48.4 | 898,521 | 55,355 | 11,586 |
| B · add reference | 8/8 | 21.0 | 31.2 | 39.7 | 753,137 | 55,604 | 11,660 |
| C · add properties and proofs | 8/8 | 27.7 | 28.1 | 51.7 | 1,079,332 | 84,774 | 12,431 |
| D · add history and timings | 8/8 | 21.2 | 28.8 | 45.5 | 964,621 | 76,043 | 12,022 |

Median final file times equalled median first times in each group.
Means expose the cost of later revisions. B's mean rose from 22.1
to 31.2 s. The largest time differences across conditions were on
the sparse task. All A and B first drafts arrived in 17–23 s there,
compared with 32–58 s in C and D. All four C and D sessions read
Lean source and timed variants. These are observed associations
across four attempts on each side.

Group B used almost the same uncached input and output as A. Adding
the property and proof bundle in C coincided with **52% more uncached
input** than B, and 6.6% more output. D used less than C despite
receiving more information. Neither time nor token use followed a
consistent ordering across tasks. All sessions together consumed
271,776 uncached input, 3,695,611 cached input and 47,699 output
tokens. These are inference counts, with no conversion to money.

Median added plus removed lines were 24, 19.5, 21 and 19.5 for A
through D. Only three sessions rewrote the submitted module after
their first observed version. [Recovering the four intermediate
drafts](data/drafts.json) by hash revealed that every first version
already passed. Separate paired tests of the revisions found the
following.

* [B, dense](data/sessions/s26/result.json) replaced packed bit
  enumeration with a sequential cell scan. The final version arrived
  34.6 s later and saved 27% and 14% against the draft on the two sizes.
* [B, sparse](data/sessions/s27/result.json) changed a push loop to
  validation followed by collection, then adjusted formatting. The
  final version arrived 38.9 s later and saved 24% and 28% against
  the first draft. The formatting step made less than 1% difference.
* [A, dense](data/sessions/s28/result.json) edited a comment. The
  second write was 12.1 s later and the linked binary was identical.

The last two cosmetic changes delivered no clear runtime benefit.
The intervals between writes include checking time. Charging them
entirely as avoidable effort would exaggerate waste. Both substantive
rewrites improved performance. No extra delivered versions in C or D
does not rule out exploration in temporary programs.

### Performance and incorrect retention

[Paired observations](data/times.json) · [Per-implementation results](data/performance.csv)

Each range below spans the paired median ratios of all eight
submissions on two sizes. Compare rows only with their named control.
The measured CPU's sibling recorded zero active ticks out of 613.
The grid inputs in these comparisons were generated independently
of the development pilot.

| Change | Control | Submission time / control | What happened |
|---|---|---:|---|
| Sparse uniform | Original byte marks with new amount | 0.395–0.531 | Four staged values and four packed the marks |
| Corrected readings | Full snapshot, latest wins | 0.035–0.049 | Five walked backwards and three staged values |
| Distinct IDs | Validated direct loop | 0.995–1.032 | All eight removed scratch storage |
| Dense uniform | Full snapshot with new amount | 0.418–0.858 | Six marked then scanned, one enumerated bits, one copied |

**No submission regressed against its frozen control** under the
10% and seven-of-nine rule. A full copy took 11–12 times the original
marks on the two sparse workloads. On the dense workloads the original
marks took 1.95 and 1.89 times the copy. The reversal survived the
change to a configurable increment. Retaining the old marks on the
distinct workload would have cost about 3.8 times the direct loop.

The frozen controls are useful baselines but weak estimates of what
a maintainer can achieve. The most informative example is the two D
sessions on dense traffic. [s30](data/sessions/s30/update.rs) adopted
the recorded snapshot alternative in 20.7 s. [s14](data/sessions/s14/update.rs)
ran a local comparison and delivered a mark-then-scan implementation
in 42.4 s. Both improved the old code. The faster-to-deliver alternative
took longer to run.

**Placement check.** Repeat those two deliveries, the other dense
control programs and [s28](data/sessions/s28/update.rs) with four
linker build ID lengths. Across the eight size and placement pairs
s30 took **1.48–1.71 times** s14. Its ratio to the snapshot control
itself ranged from 0.85 to 1.01. The small advantage over that
control depended on placement. Within each executable variant the
normalised instructions matched at all four placements in main and
in apply where separately emitted. See [linked identities and raw
measurements](data/layout.json) and the [check](placement.py).
This is a follow-up prompted by the results. Nothing establishes
that the historical notes caused either choice.

## What is worth retaining?

The [preparation measurements](data/effort.json) give some scale.
For the sparse issue the runnable reference added 504 bytes.
Properties and the imported proof project added 28,399 bytes,
including dependencies for the larger grid model. The history
added 1,072 bytes. Checking the existing Lean model cost a median
937 ms clean and 136 ms cached. Repeating the development pilot
took 121 ms to compile and 542 ms to run. These are regeneration
costs. They exclude writing, maintaining and deciding to trust the
artefacts.

For this component I would keep the following arrangement.

1. **Keep a runnable reference and a short statement of the assumptions.**
   The reference was cheap to supply and every eligible session read
   it. The key facts are which state a reading observes, when later
   readings can be discarded and what must remain unchanged on
   rejection. Source alone also sufficed here. A correctness benefit
   for the extra evidence remains unmeasured.
2. **Link to proof sources on demand.** A model can explain the scope
   of an optimisation even when its code no longer matches the
   maintenance request. The two proof-bearing groups saw both
   explanations and proofs. Their separate effects remain unknown.
   The measured token cost gives a reason to test selective loading.
3. **Record the conditions and alternatives behind a performance
   decision.** Include the crossover, inputs and a way to rerun
   the comparison. A winning implementation can become a useful
   fallback while another change beats it. The snapshot case shows
   why an environment should leave room for another candidate.

The evidence is deliberately narrow. There are two attempts per
issue and group, one small kernel, explicit contracts and one CLI
configuration. Independent sessions can still share cached prefixes,
machine load and model biases. All groups had perfect observed
acceptance. This leaves little room to detect an improvement, and
there is substantial variation within groups. No general ranking of
the artefacts or return on their lifetime maintenance cost follows.

**Next experiment.** Keep the reference fixed. Cross a concise
property summary with access to proof sources on a multi-file change
where the caller silently stops establishing a precondition, like
[Experiment 15](../15-conditional-evolution/report.md). Add an
on-demand retrieval condition and record whether anyone asks for
the missing fact before editing. Calibrate difficulty on separate
issues and reserve new witnesses. That would test a harder maintenance
decision before investing in more tooling.
