# Experiment 20 — Do intermediate representations help verification?

[Plan](../../experiment-20-intermediate-representations.md) · [Results](#results) · [Reproduce](reproduce.md)

**Checked proofs helped most when they let agents skip an entire
invariant argument.** All 48 sessions proved the required theorem.
For the ring queue, giving agents checked proofs alongside the
statements cut mean time to first success from 36.2 to 23.1 seconds.
Every one of those four agents reused the functional queue theorem.
The compaction saving was smaller. Packed queries were slower in the
proof-equipped group, where three agents took a direct route anyway.

## 20.1a — Calibrate proof work

**Aim.** Find a budget that allows several rounds of proof development
and check that the monitor can recover earlier drafts. Six independent
endpoint-only [pilot sessions](data/runs/) had 150 seconds each. The
first three solved [fusion](fusion/Task.lean) or a
[running sum](prefix/Task.lean) in one observed draft. The fusion
agent reduced the array to a list and used induction. Both prefix
agents independently generalised over the accumulator and output.

**Follow-up.** These turns took just 16–21 s. Add three sessions
on [array rotation](shift/Task.lean), which requires reasoning about
a changing buffer. All three used an indexed invariant, revised
their proofs and finished in 41–42 s.

**Decision.** Allow 120 s per main turn, roughly three times a rotation
turn for the more involved representation obligations. Run the four
planned blocks, keeping all pilots out of the comparison.

## 20.1b — Check the tasks and grader

**Aim.** Give each problem a public contract, an executable alternative
and a genuine last step left to the maintainer. Use the pinned Std
library in all sessions. [Prepare](prepare.py) extracts the catalogue
from the checked theorem headers. The intermediate modules use
structural recursion with no additional termination lemmas, custom
tactics, global simplification rules or axioms.

| Task | Supplied intermediate step | Still to prove | Common automation |
|---|---|---|---|
| [Compaction](compact/Task.lean) | [Write into a separate destination](compact/Steps.lean) | Writing behind the reader preserves unread input | [1 of 4](data/compact-checks.json) |
| [Packed symmetric difference](bits/Task.lean) | [Fuse words in Nat](bits/Steps.lean) | Connect word shifts, masked offsets, truncation and the low bit to membership | [2 of 3](data/bits-checks.json) |
| [Ring queue](ring/Task.lean) | [Move from a list to functional memory](ring/Steps.lean) | Show that array indexing and updates implement this memory | [0 of 4](data/ring-checks.json) |

**Results.** After introductions and simplification with the relevant
definitions, grind closed fresh_spec, project_bit and project_xor.
None of the three final contracts closed. These are small probes of
default automation. The hidden controls proved all contracts. The
[grader](grade.py) rejected a changed target, weakened theorem, gap
and extra axiom in each task. Replay of the six pilot sessions found
one already passing first rotation draft and two that needed repair.

The [native checks](data/benchmark.json) passed 511 compaction cases,
32,175 packed queries (including indices beyond 64 bits) and 24,576
queue traces. The [benchmark](bench.py) builds one binary per problem
with Lean and leanc -O3. After one warm-up use nine shuffled pairs on
CPU 4, including process startup, input generation and checksum.

| Workload | Median target / reference time |
|---|---:|
| 150 arrays of 20,000 values, about 3/7 retained | 1.106 |
| One million queries over 256-word sets | 0.216 |
| 60 traces of 1,024 queue operations at capacity 128 | 0.234 |

**Decision.** Keep compaction as a negative performance case. Its
explicit cursors cost more than fresh filtering on this workload.
The other two candidates show useful savings. These short checks
establish context for proof tasks, with no allocation guarantee or
claim about other workloads. Each condition gets the identical target.

## 20.2 — Observe the independent sessions

**Aim.** Compare a common target (A), intermediate code (B), code and
plain-text claims (C) and those materials plus importable proofs (D).
See the [frozen rules](protocol.md) and [assignment](data/freeze.json).
Each block contributes one observation per cell.

**Block 1.** All twelve reached a checked proof. The first passing
ring proofs took 37.9, 37.3, 38.7 and 24.9 s in A–D order. The first
three connected array slots directly to the list. D proved a memory
correspondence and used model_spec. D also used copy_spec on
compaction, while the packed query session went directly to
Nat.testBit without inspecting the extra material. Continue unchanged
to test whether these choices recur.

**Block 2.** All twelve passed again. D reused the queue simulation
and finished that proof in 23.2 s against 31.0–37.5 s in A–C. The
other two D sessions took different routes from block 1. The first passing compaction draft
used only written, a single update lemma. Packed queries reused
fused_spec. Session s24 produced a passing draft, broke it and
restored it. Keep first-pass and final acceptance separate.

**Block 3.** All twelve succeeded. The D queue submission reached a
passing draft in 25.2 s with model_spec, repeating the first two
blocks. The D compaction proof again used written alone. The D
packed query session displayed Proofs.lean and chose a direct
argument. Two passing query drafts failed on a later edit before
recovering. Reviewing snapshots is already useful for separating
initial proof discovery from subsequent changes. Retain the planned
fourth block without escalating difficulty.

**Block 4.** Every submission passed, with D queue time at 18.9 s.
Compaction used copy_fresh to relate a separate destination to the
fresh array. The D packed query session took 36.5 s without displaying
or depending on the extra material. End the study here as planned.
After scoring, release the feasibility proofs for
[compaction](compact/Control.lean), [packed sets](bits/Control.lean)
and [the ring](ring/Control.lean).

## Results

### 20.3 — What did the extra material change?

**Completion reached the ceiling.** Every session passed at least once
within the 120 s budget and delivered a passing final file. There were
no replacements. The [attempts](data/attempts.csv) give each session
equal weight. The table reports mean seconds from process launch to
the first observed passing file. The last three columns show seconds
saved by each addition. Negative values mean it took longer.

| Task | A endpoints | B + programs | C + claims | D + proofs | Add programs | Add claims | Add proofs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Compaction | 29.08 | 29.69 | 27.35 | 24.53 | −0.61 | 2.34 | 2.81 |
| Packed sets | 26.72 | 24.78 | 24.05 | 28.36 | 1.94 | 0.73 | −4.31 |
| Ring queue | 32.90 | 36.67 | 36.16 | 23.06 | −3.78 | 0.52 | 13.10 |

![Seconds and output tokens for each of 48 sessions](sessions.svg)

The [cell summaries](data/cells.csv) include individual block values.
The [contrasts](data/contrasts.csv) report direction by block and
sensitivity to omitting one block. Sessions ran concurrently. Times
include CLI startup, service latency, local checks and edits. Each
cell has four observations from one task on one host. Shared caches,
model behaviour and scheduling can correlate them. There is no
estimate here of success rates across different applications.

**Evidence access.** We looked for the full supplied file text
in [recorded command output](data/displayed.csv). Steps appeared in
9/12 B, 11/12 C and 10/12 D sessions. The separate claims file
appeared in 7/12 C and 8/12 D. Proofs appeared in 10/12 D. A session
can see theorem statements inside Proofs without opening Claims.
These counts describe what was displayed. They cannot establish
what influenced a choice.

**Mechanical use.** The [dependency table](data/dependencies.csv)
covers every passing draft. We followed references from the body
of answer through local and supplied declarations, distinguishing
the type of each declaration from its body. The graph stops at
the fixed task and common library, recording the names reached
there. The grader separately checks transitive axioms. A formal
reference can come from automation. Independently recreating a
lemma with the same name does not count as reuse. No B or C first
success depended on a supplied intermediate program. For D, nine of
twelve first successes used at least one catalogue theorem and seven
used a supplied intermediate function. At final submission these
counts were **eight and seven**. The [first and final comparison](data/transitions.csv)
identifies the change in s15.

#### Ring queue

All 12 A–C sessions related the underlying array directly to the
logical queue. Each introduced three slot lemmas and a simulation
argument. A typical invariant equates the physical location of each
live element to the corresponding list entry. Empty queues, wraparound
and zero capacity must remain consistent after every operation.
Even the four A sessions independently found this structure.

All four D sessions proved that array reads and writes implement
functional memory, then applied [model_spec](ring/Proofs.lean).
That theorem already handles the queue invariant. The proof term
in s04 directly cites model_spec and transitively reaches slot_bound,
slot_ne and slot_next. Compare the first passing files with
`python3 inspect_run.py s11 source 2` and
`python3 inspect_run.py s04 source 2`.

D beat C in all four blocks. Omitting any one block leaves a saving
of 10.2–15.4 s. D also beat A by 9.8 s on average. Mean full-turn
time fell from 44.2 s in C to 29.0 s in D. Mean output fell from
1,354 to 710 tokens while uncached input rose from 7,825 to 9,527.
This is the clearest case for preserving an already checked theorem
with a useful interface.

#### Stable compaction

The first twelve A–C proofs all related the written prefix and the
filtered unread suffix directly to the result. All four C sessions
factored out a write lemma, including two that did not display the
catalogue. One A and two B agents also gave that lemma a separate
name. Seeing a similar lemma in a submission is weak evidence of
influence.

In D, s06 and s41 linked the final cursor loop to copyKept and reused
its proof. The first successes in s15 and s28 kept the direct
invariant and borrowed only [written](compact/Proofs.lean). In s15,
the first proof imported that lemma at 21.7 s. By 28.9 s the agent
had removed the import and proved the same fact locally using the
same sequence of list lemmas. Inspecting the final dependency graph
alone would miss this reuse. The record cannot establish why the
agent made the change.

D finished ahead of C in all blocks, although
one pair differed by under 0.1 s. Omitting one block leaves 1.5–3.8 s
saved. C also finished ahead of B in three blocks. Small differences
and incomplete inspection make the mechanism less clear here.

#### Packed sets

All 16 first successes reached the standard results for word shifts,
modular truncation and XOR, including Nat.testBit_xor. Fourteen
introduced a named extraction or projection lemma. The task still
required the observation that converting an arbitrary natural index
to a machine word preserves its low six bits.

Only s19 used [fused_spec](bits/Proofs.lean). The other three D
sessions proved the result directly, including s25 after displaying
the proof. D was slower than C in all blocks. The slowest, s38,
did not display the material and needed three attempts to finish
the bit extraction and bounds argument. Attributing those delays
to reading proofs would be misleading. No measured gain here
justifies maintaining this particular proof bundle solely for reuse.

### 20.4 — Costs, limitations and decisions

**Replay.** We checked 105 observed drafts. Of these, 82 passed.
Thirty-two sessions succeeded on the first observed draft. Four
packed-query sessions (s24, s31, s33 and s47) temporarily broke
working proofs during further edits. Typical failures included
unsolved simplification goals and incorrect replacements of
deprecated rewrite names. With no incomplete final submissions
there is no partial-success comparison. The archives preserve
the failed obligations. A second replay in a temporary copy matched
the outcomes and accepted dependency edges for all six pilots and
48 scored sessions.

The main turns totalled 1,735.1 session seconds, 3,950,139 cached
input tokens, 347,854 uncached input tokens and 47,907 output tokens.
Offline replay took 69.1 summed seconds inside the two Lean grading
commands, excluding packet preparation. Recorded commands allow
inspection of interactive tests, but their individual Lean execution
times were not separately metered. The grader proves Lean source
contracts under the [stated trust policy](protocol.md).

**How much reuse might pay for preparation?** The [setup inventory](data/setup.csv)
gives source sizes and mean module build times. Rebuilding Task cost
0.20–0.21 s, Steps 0.19–0.21 s and Proofs 0.21–0.32 s. The 277–605
byte claim catalogues were extracted from the proof headers. This
avoids counting the same authoring effort twice. We did not meter
authoring time separately for programs, statements and proofs or
observe upkeep across revisions. There is no measured lifetime
break-even point.

For planning, suppose an addition costs **60 seconds** to prepare,
including its initial check. Subtract the extra prebuild time per use
from the observed saving, giving no credit for a negative difference
in build time. Divide 60 by that net saving and round up. Restrict
this exercise to equal success counts with positive savings after
omitting any one block. The ranges vary the time saving by dropping
one block, keeping the prebuild estimate fixed. They are sensitivity
checks, not confidence intervals.

| Increment | Net seconds saved per use | Uses to recover 60 s | Range | Uses to recover 300 s |
|---|---:|---:|---:|---:|
| Compaction B → C | 2.34 | 26 | 19–38 | 129 |
| Compaction C → D | 2.54 | 24 | 18–49 | 118 |
| Packed sets A → B | 1.75 | 35 | 23–69 | 172 |
| Ring queue C → D | 12.77 | 5 | 4–7 | 24 |

These [scenarios](data/reuse.csv) price repeated use on comparable
tasks with an unchanged library. They omit future repairs and model
pricing. Program access alone showed no consistent benefit across
the three problems. The comparison assigns availability, not actual
use. D supplies proof source and certified results together. The
observed strategies explain a plausible mechanism without isolating
the effect of reading a proof from invoking it.

**Recommendation for the next study.** Make the queue the primary
case for charging construction and repair costs. Compare a storage
change that preserves the functional queue theorem with an operation
change that invalidates its assumptions. Keep compaction as a case
of local lemma reuse and the packed query as a case with strong
standard library support. Calibrate on longer tasks with independent
obligations. All current successes were within 41 s, so another
comparison at this difficulty would have little room to detect a
difference in completion. Revisit the later plans after reviewing
these results.
