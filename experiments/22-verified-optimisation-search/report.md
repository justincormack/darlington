# Experiment 22 — The economics of verified optimisation search

[Plan](../../experiment-22-verified-optimisation-search.md) · [Reproduction](reproduce.md)

## 22.1a — Establish the contracts and timing references

**Aim.** Check that the same external gate accepts ordinary Lean
implementations and catches invalid changes before any search begins.

**Results.** Both baselines checked under the pinned Lean toolchain.
The [compaction contract](compact/Spec.lean) observes both the ordered
sequence and the sum in UInt32, including overflow. The [baseline](compact/Baseline.lean)
filters into a fresh array and reduces it separately. The [queue contract](fifo/Spec.lean)
is byte-identical to Experiment 21's reject-on-full FIFO. The private
timing reference is that study's 1Aflat draft 5, a specialised array
worker with bounded wraparound and reversed replies.

In [11 negative controls](data/controls.json), changing order, dropping
the last input, perturbing the sum, using a mask without establishing
eligibility or accepting a full push broke the supplied proof. For
each case study, the external check also rejected a weaker theorem,
a proof gap and an extra axiom. This tests the gate on known fixtures.
The proof establishes the source contract. It does not establish the
compiler's correctness or make unreviewed submissions safe to execute.

**Decision.** Retain these two references and measure native candidates
against them. Keep the evaluator's code and proofs outside future search
packets. The pilot will explore performance variation before asking
agents to spend time verifying a search space.

## 22.1b — How much useful variation do the first families produce?

**Aim.** Test whether ordinary source changes yield distinct native
workers, change performance and interact with workload properties.
These are private calibration runs. Only the two references have
external proofs. No scored searches have seen these results.

[Compaction](generate.py) varied pushing to a reserved array, setting
slots in a fresh array and reusing the input. The last two allowed
writing every element at the output cursor or writing only on a
match. Each strategy crossed unroll factors 1, 2 and 4 with reduction
after filtering, fusion with one sum or fusion with two sums for
widths above one. The queue crossed flat or blocked storage with three
indexing and three reply strategies.

**Results.** All 60 binaries passed the independent Python checksum
checks, including 144 short compaction cases or 2,304 queue traces
per applicable binary. The ten pilot seeds also matched. Each
alternative had a distinct [linked code fingerprint](data/workers.json)
within its case. In the [paired results](data/summary.csv), lower
ratios are better. The reference is 1.0 in each class.

| Case | Alternatives | Best aggregate ratio | Worst | Best generated setting |
| --- | ---: | ---: | ---: | --- |
| Compaction | 40 | 1.267 | 3.655 | Reserved push, width 4, separate reduction |
| Queue | 18 | 1.044 | 1.856 | Flat, modulo, reversed replies |

The aggregate hides real interactions. On sparse long inputs, width
one with a separate reduction cost 1.64 times baseline with unique
storage reuse versus 2.61 with a fresh fixed-size store. With a
retained snapshot those ratios were 6.59 and 6.01. For flat queues
using bounded wraparound, an array of replies beat a reversed list
on bursts (0.89 versus 1.04) and lost on the first class (1.50
versus 1.02). Close rankings remain uncertain.

The first sweep cost 15.2 elapsed seconds to build with four jobs.
Summed command times were 13.0 s for solution elaboration and C
generation, 14.0 s for harness generation and 30.9 s for native
compilation and linking. The measurement script took 21.0 s
including input checks and process overhead. Sibling CPU 12 recorded
3 busy ticks in 1,754 during paired runs.

**Decision.** No generated point improved aggregate performance
over its reference. Keep the queue as a small comparison. Before
freezing the primary case, try the library traversal. The generated
baseline C uses a machine-sized index and `lean_array_uget_borrowed`.
The width-four push worker uses `lean_array_get_borrowed` with
natural-number indices. This observation suggests an experiment,
without isolating the cause of the difference.

## 22.1c — Can a checked family exploit the library traversal?

**Aim.** Keep the filter decision inside the array library's traversal.
Compare [compaction followed by reduction](compact/Reserve.lean) with
[a single fused fold](compact/Fused.lean). Each proof quantifies over
the complete capacity policy, including dependence on the threshold
and input. The accumulator invariant permits an arbitrary existing
output prefix and, for fusion, a starting sum.

**Results.** The [12 instances](library.py) all passed a separate
Lean replay of the exact target and answer, then native checksum
checks on new seeds. The two shared proofs cover empty, 1/32, half,
full, threshold-proportional and rounded initial reservations.
The [first measurements](data/library-summary.csv) favoured a
full reservation with separate reduction (0.836). A fused fold
with the same reservation scored 0.977. Empty reservation and a
separate sum scored 1.009, close to the ordinary library baseline.

The original sparse, unique class always ran first in a new process.
Its 0.431 ratio with full reservation warranted a check. We repeated
three candidates with fresh seeds, rotating all ten classes through
first position and varying code placement. The four builds of each
worker had the same symbol size and distinct addresses modulo 64.

![Relative time at four placements and capacity retained on sparse inputs](pilot.svg)

| Traversal | Reservation | Aggregate range, four placements | Faster than reference |
| --- | --- | ---: | ---: |
| Separate sum | Full | 0.826–0.938 | 4/4 |
| Separate sum | Half | 0.825–0.915 | 4/4 |
| Fused sum | Full | 0.909–1.107 | 1/4 |

The sparse unique ratio for the first row varied from 0.79 to
1.11. The extreme original effect did not repeat. Both order and
placement changed in this diagnostic, so the difference cannot be
assigned to either alone. Half and full traded places. Fusion's
ranking crossed the baseline. These are [paired observations](data/sensitivity.csv)
on one host, with the candidate and baseline shifted together.

The [capacity probe](data/capacity.json) found 131,072 slots with
full reservation versus 7,160 at baseline across four unique sparse
arrays holding 4,138 live words. Half reserved 65,535 slots. These
are capacities at return, before consumption and destruction. They
do not measure peak process memory. At high selectivity the same
full policy used 131,072 slots versus 131,064 at baseline.

Native build plus separate proof replay for the 12 instances and
reference took 6.5 elapsed seconds with four jobs. The 12 external
replays alone totalled 8.3 command seconds, including recompiling
the proof in each file. Authoring was unmetered in this calibration.
No scored workflow can claim these proofs or their setup time.

**Decision.** Keep compaction as the primary case. Library traversal
and initial capacity deserve inclusion in the evaluator space. Retain
the negative explicit loops. Rotate workload order in future runs,
check contenders under more than one placement and report output
capacity alongside runtime. An aggregate speed improvement can
consume considerably more storage. These pilots establish useful
search variation. They do not determine which search workflow wins.

## Next stage

The [proposed scoring protocol](protocol.md) carries the pilot's
timing, placement and capacity findings into the independent trials.
The four-way search and matched proof comparisons remain unrun.

## 22.2a — Dry run and freeze

**Aim.** Exercise the timed submission path before enrolling any
search. **Results.** The dry run accepted a checked compaction
family member, speculative FIFO and verified FIFO. It rejected an
unproved family candidate, a FIFO with incorrect replies and a proof
gap. All six cumulative proof gates accepted known correct solutions.
**Decision.** Freeze the [study design](protocol.md) and use the same
[submission tool](study/submit.py) throughout. No dry run contributes
to the comparisons.

## 22.2b — First block of agent-directed searches

**Aim.** Run the four workflows on each task with 300 s from reveal.
Separate tested candidates from verified ones by the completion of the
submission tool's external checks. Keep the [session records](data/trials/)
and the inspected proof histories. Counts here precede deduplication.

| Workflow | Compaction tested | Verified | FIFO tested | Verified |
| --- | ---: | ---: | ---: | ---: |
| A · individual | 13 | 13 | 13 | 13 |
| B · selective | 35 | 2 | 31 | 4 |
| C · family | 43 | 43 | 62 | 62 |
| D · hybrid | 20 | 19 | 21 | 21 |

**Results.** All eight sessions finished within budget. Both C sessions
recorded their plan before the first successful submission. The
compaction search tried a family of unrolled loops with machine-sized
indices and an in-place alternative. The queue search explored two
lists, an occupancy or free space counter and different reply builders.
Both fit the contracts. The queue ticket allowed changing representation.
The compaction hybrid's best training result was an outside candidate
combining a write cursor and a fresh store with runtime selection.

**Decision.** Retain the two remaining blocks unchanged. A single
compaction submission (1C, p01) spent 34.7 s inside workers in six
training executions. Preserve it as a negative finding and inspect
whether it copies the backing array. Measure every nominated candidate
on the full reserve. For retrospective comparisons only, omit repeat
timings of unselected candidates whose median training process spent
over one second inside workers. Keep these candidates in the cost,
proof and diversity counts. Record any such omissions. This supplemental
cutoff was chosen after observing training, before reserve evaluation.

## 22.2c — Repeat with fresh searches

**Aim.** Check how much the number of trials and the time of the best
training candidate vary across sessions given the same tasks.

| Workflow | Compaction tested | Verified | FIFO tested | Verified |
| --- | ---: | ---: | ---: | ---: |
| A | 12 | 12 | 14 | 14 |
| B | 22 | 5 | 25 | 4 |
| C | 69 | 69 | 42 | 42 |
| D | 28 | 23 | 9 | 9 |

**Results and decision.** C again completed the most verified
submissions. The third successful compaction submission in 2C had
the best training time of its 69. In 2B the selective search's best
verified compaction submission came last. The 2D FIFO session ran
out of time. Keep its nine completed submissions and leave inference
counters missing. Do not infer a winning strategy from training.

## 22.2d — Final block and training decisions

**Aim.** Complete the third independent replication and fix the
candidate pool before opening the reserve.

| Workflow | Compaction tested | Verified | FIFO tested | Verified |
| --- | ---: | ---: | ---: | ---: |
| A | 14 | 14 | 14 | 14 |
| B | 16 | 5 | 29 | 5 |
| C | 79 | 79 | 63 | 63 |
| D | 14 | 13 | 16 | 16 |

**Results.** All eight finished. In 3C compaction, 79 successful
submissions yielded only 38 different generated Solution C files.
Several unroll, capacity and branch choices collapsed before linking.
The selective and hybrid searches both found substantially better
training times than this family. Both also had fewer verified entries
than the family. Use linked code and reserve results to check whether
either distinction matters.

**Decision.** All six C sessions recorded a single plan in their
accepted submissions. Two FIFO plan snapshots first appeared within
13 ms after submission start, inside the 50 ms polling interval.
The tool captured the plan with the submission. No search explicitly
overrode training selection. Use the frozen default rule throughout.

## 22.3 — Matched proof effort

**Aim.** Isolate proof reuse from the choice of algorithm. Six fresh
sessions each received the same six [fixed functions](tickets.py),
in order, with 180 seconds to prove them. The first three gather
then reduce. The last three fuse these passes. Within each trio the
initial reservation varies. All proofs through each milestone had
to check together. Every session reached all six. Independent replay
also accepted all 36 cumulative milestones.

| Seconds from launch | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Individual mean | 21.3 | 27.6 | 32.1 | 42.1 | 47.4 | 52.9 |
| Shared mean | 20.6 | 24.9 | 29.4 | 41.0 | 45.3 | 50.2 |
| Paired wins for shared | 1 | 2 | 2 | 2 | 2 | 2 |

**Results.** The [individual trials](data/matched.csv) adapted
near-identical local inductions. The shared trials supplied a generic
lemma per traversal and instantiated it at different capacities.
Changing traversal still cost a further 11.7 s on average with sharing,
versus 10.0 s individually. Mean cumulative cost favoured sharing
from the first result, but the pairs disagreed. In block 1 sharing
recovered its initial cost at definition 2 and finished in 52.4 vs
57.7 s. Individual proof had two failed submissions there. In block
2 sharing never caught up (50.5 vs 45.3 s). In block 3 sharing led
throughout (47.5 vs 55.8 s).

Mean submission command time was 4.74 s shared vs 5.30 s individual,
including 3.32 vs 3.50 s for the external checker. Mean complete turns
used 54.3 vs 56.7 s and 1,234 vs 1,183 output tokens. These totals
include authoring and service delays. No participant received a proof
from the pilot. The matched sessions ran concurrently, with independent
replay of the earlier searches on the two remaining physical cores.

**Conclusion.** The mean saving was 2.8 s over six deliveries, smaller
than the variation across blocks. These proofs were cheap to adapt
either way. This comparison provides no reliable break-even count
and cannot explain a several-fold difference in search throughput.

## 22.4a — Why one family member stalled

**Aim.** Test the copy hypothesis from the first block. In 1C's
`p01` the code computes a tentative update before the retention
test and passes the original array down the rejection branch. It
skips a write when the read and write cursors coincide. In `p10`
both outcomes take the updated array. The observable result is
unchanged in both cases.

**Results.** The generated loop for `p01` increments the array
reference count just before calling `lean_array_uset`. That primitive
checks exclusivity and copies shared storage in this runtime. A
[diagnostic build](copy_probe.py) counted non-exclusive writes across
800 calls at lengths around 509 and 381, including retained snapshots.
All outputs passed the independent checksum.

| Candidate | Writes | Non-exclusive | Sum of array lengths at non-exclusive writes |
| --- | ---: | ---: | ---: |
| 1C submission 41 · p10 | 312,848 | 400 | 156,424 |
| 1C submission 44 · p01 | 311,942 | 311,942 | 122,474,460 |
| 1D submission 9 · trim | 304,646 | 392 | 152,323 |

**Conclusion.** Every observed write in `p01` reached the copy
path. The [counts](data/copies.csv) explain the risk of quadratic
work even on initially unique inputs. They measure neither total
allocated bytes nor time. The shortened lengths also affect hybrid
dispatch. Keep this example as a reason to inspect ownership in
generated code and retain negative trials.

## 22.4b — What did each workflow buy?

**Aim.** Charge the whole search from reveal, including preparation.
Compare code coverage, proof work, native build cost and viable delivery.
Three independent sessions per cell had 300 s each. A proves each
candidate, B proves selectively after testing, C sweeps a declared
family and D combines a family with outside choices. The [session
guide](study.md) describes how to inspect the records.

| Task | Method | Tested / verified submissions | Distinct tested / verified workers | Lean source s | External check s | Harness + native s | Tests + timing s | Output tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | A | 39 / 39 | 38 / 38 | 19 | 29 | 31 | 2 | 24,693 |
| Compact | B | 73 / 12 | 45 / 11 | 34 | 8 | 67 | 5 | 21,783 |
| Compact | C | 191 / 191 | 101 / 101 | 76 | 109 | 159 | 47 | 23,751 |
| Compact | D | 62 / 55 | 50 / 44 | 38 | 33 | 51 | 4 | 23,269 |
| FIFO | A | 41 / 41 | 41 / 41 | 22 | 30 | 33 | 2 | 23,677 |
| FIFO | B | 85 / 13 | 67 / 13 | 28 | 9 | 77 | 4 | 22,824 |
| FIFO | C | 167 / 167 | 109 / 109 | 109 | 97 | 147 | 7 | 21,554 |
| FIFO | D | 46 / 46 | 46 / 46 | 31 | 32 | 43 | 2 | 14,915* |

Totals sum within-session distinct linked fingerprints. The same
worker can count again in another independent search. *The 2D FIFO
timeout leaves whole-turn inference counters for only two sessions
in that cell. [Effort](data/effort.csv) has cached and uncached
inputs and [commands](data/commands.csv) has stage times. Across
24 searches the recorded submission steps took 1,384 command seconds
in 6,879 elapsed session seconds. These are summed wall intervals.
They do not identify CPU time, inference latency, individual proof
authoring cost or the exact split of overlapping activity. No human
steered the searches. Common setup, pilot work and independent
evaluation are outside arm budgets. Their authoring cost was unmetered.

**Results.** Of 747 completed submission records, 43 failed in Lean
source elaboration. The other 704 passed tests and training, 564 with
proof. There were no additional native build or oracle failures in
these records. The count excludes incomplete attempts such as 1C's
aborted m01 batch. Their elapsed costs remain charged. All completed
successful submissions were rebuilt, matching the original generated
Solution C, with independent checks for every proof. Recorded clean
rebuilds took 1,420 summed seconds. That excludes evaluator debugging
and repeated builds, including a separate clock check needed for
one inlined candidate.

C delivered 210 distinct verified workers in six searches, compared
with 79 for A, 24 for B and 90 for D. That is 7.0, 2.6, 0.8 and
3.0 per budgeted minute respectively. C's first verified result
took 25–28 s including declaration, typically a baseline. Its median
subsequent successful submission took 1.75–2.08 s across sessions.
More proof and generator work came later. All six C sessions reached
20 distinct workers. B reached 20 in four, D in two and A in none.
No session reached 50. Every session submitted a tested result by 30 s.
B had verified results in only one of six by then, five by 60 s and
all by 120 s. The other methods had all six by 30 s.

**Interpretation.** The advantage in C is the throughput of a whole
workflow. Agents generated proofs for individual instances, including
specialised inductions, and composed checked lemmas. No check establishes
the legality or exhaustive coverage of each entire declared product.
For example, 3C FIFO counted conditional push/pop fusion as unrolling
and reused coordinates while changing which loop received a noinline
attribute. C spent more on compilation and verification even with
similar whole-turn output budgets to A. Automating many submissions
per decision was feasible. Attributing the gain solely to reusable
theorems would go beyond the matched evidence.
