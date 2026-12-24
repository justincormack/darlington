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
