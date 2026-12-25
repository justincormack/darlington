# Experiment 22 — The economics of verified optimisation search

[Plan](../../experiment-22-verified-optimisation-search.md) · [Reproduction](reproduce.md)

## Main finding

**The family workflow explored 2.66 times as many distinct verified
workers as individual proof in the same budget. The extra coverage
did not reliably yield faster programs.** In 24 five-minute searches,
the largest compaction gains came from switching between two algorithms.
Selective and hybrid searches each found that combination in two of
three blocks. On FIFO the individual and selective workflows finished
within the 5% comparison margin. In six separate proof sessions,
sharing saved an average of 2.8 seconds across six functions, with
one pair favouring individual proofs throughout.

Read the [held-out results](#225b--independent-reserve-and-storage),
[search curves](search.svg), [individual trials](individual.svg) and
[conclusions](#226--conclusions). The [study guide](study.md) links
the source submissions, measurements and audit commands.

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

## From pilots to live searches

The [frozen protocol](protocol.md) carries the pilot's timing,
placement and capacity findings into 24 independent searches and
six matched proof sessions. Each session used a fresh ephemeral
CLI thread. The model was the CLI default. An exact backend model
revision was unavailable. Isolation was procedural, with work
directories and explicit restrictions on outside material. No
common search cache, pilot proofs or other sessions' results were
supplied. Shared service and machine caches can still affect elapsed
times.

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

Worker counts sum within-session distinct linked fingerprints. The same
worker can count again in another independent search. \*The 2D FIFO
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

## 22.5a — What the searches compiled

**Aim.** Check whether the extra coverage delivered different
implementations and whether generating proofs left residual costs.
The [linked records](data/replay/) give function sizes, addresses and
normalised instruction hashes for the first placement. There were
459 fingerprints across all 704 submissions when pooling sessions.
Names and unused helpers can change that count. See the [guide](study.md)
for the grouping rule and the inline exception.

**Compaction.** Two independent searches converged on a fused,
machine-indexed loop with full reservation. The selective submission
2B/9 and family submission 3C/5 had identical Solution C, a 1,164-byte
linked worker and identical fingerprint. Individual submission 1A/2
and family submission 3C/3 had different C, but the same 1,548-byte
linked functions for a fold over a pair. Both examples support
specialisation without residual proof costs in the measured worker.

The three C finalists used a fresh output with capacity for all
inputs. The 1C/30 block worker unrolled eight steps. In the linked
2,177-byte `l_block___redArg` there were direct calls to array push
and allocation, with no indirect calls or vector registers. The
generic application helpers visible elsewhere in Solution.c give
a misleading picture of this loop. In 3C the final training choice
was a single step despite trying multiple widths. Individual choices
also included processing pairs of elements.

All three D finalists selected paths at runtime. In 1D/9 the program
chose between a fresh output and writing at a cursor, using the
threshold, length and agreement of initial predicates. The linked
642-byte `l_compact___redArg` retains a copy fallback and calls
`l_trim`. The decision function alone occupied 2,105 bytes. 3D/12
sampled up to 24 elements. B discovered related alternatives in
blocks 2 and 3. In contrast, 2D/30 chose between four-step and
one-step fresh loops according to threshold.

**FIFO.** The public start uses list append. The searches had
freedom to change representation while retaining the FIFO contract.
They converged on front and reversed rear lists with occupancy or
free space cached. Several reuse optional values, prebuild replies
or recognise a push followed by a pop on an empty queue. That
shortcut needs positive capacity. The linked 5,511-byte `l_fast`
in 3C/61 keeps direct list reversal, mapping and allocation calls.
No indirect calls or vector registers were present there. The
specialised array baseline and pilot grid would have missed this
two-list design.

**Decision.** Keep representative function-level checks. Generating
a family did not force an extra runtime abstraction in the two matched
examples. Neither check establishes that all generic code disappears,
or that distinct fingerprints represent distinct algorithms.

## 22.5b — Independent reserve and storage

**Aim.** Compare the choices a search could actually deliver.
Use elapsed time since reveal and the two completion gates in the
[frozen protocol](protocol.md). Keep the pilot's strongest generated
choices separate. Those controls use reserve inputs after the search
and provide no selection feedback.

The reserve uses Lean 4.37.1 and leanc -O3 on the same Ryzen 7 255
as the pilot, Linux 6.12.113+deb13-amd64, CPU 4 with sibling 12
unused by this study. The loops run on new seeds with long and short
inputs around 40,957 and 381 words and 1,280 queue requests per trace.
Use the median paired runtime ratio per class, then the geometric
mean across the ten compaction or four FIFO classes. A score of 1
equals the fixed reference. The reported score for a nomination is
the median across four placements. Each placement gets one warm-up
and ten shuffled pairs. Require all four aggregates at or below 1
for parity and at or below 0.95 for robust improvement. A class
can still regress. Treat small margins and rank reversals as
unresolved.

All 126 distinct nominated submissions and both baselines achieved
four different start addresses modulo 64 at the same size for the
largest linked Solution function. The linker pads move code together.
The largest symbol need not be the hottest and the padding does
not equalise every instruction address. For retrospective comparisons
only, include first-placement observations of the other submissions
except 1C/44, the sole candidate above the training cutoff.

**Storage and size.** All twelve final verified compaction choices
retained 163,842 array slots for the same 5,234 live words on the
four sparse unique inputs of the probe. The reference retained
8,184 slots. This twentyfold difference in capacity could matter
when results are held for a long time. It does not measure peak
process memory. The [separate probe](evaluate.py) observed capacity
after the call, outside all timed binaries. Linked Solution functions
totalled 1,164–4,567 bytes for these finalists against 731 bytes
at baseline. FIFO finalists used 6,653–20,475 bytes against 7,560.

**Results.** All 11,891 reserve pairs, including warm-ups, passed
the independent checksums. This took 337 s including edge tests and
identity checks. [Removing pairs](data/quiet.csv) with non-idle,
non-I/O-wait sibling ticks dropped 21 of 960 scored finalist pairs.
The largest change to a final median was 0.0042 and no robust
classification changed. [Eight of 36](data/rank.csv) within-block
finalist comparisons changed order across placements, including A
versus C in every compaction block. The following table gives the
three verified nominations at 300 seconds in block order and then
the medians across the three sessions. See [individual results](data/deliveries.csv)
for the full ranges, worst class and first qualifying checkpoints.

| Task | Workflow | Block 1 | Block 2 | Block 3 | Median verified | Median tested | Robust verified |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | A individual | 0.811 | 0.808 | 0.802 | 0.808 | 0.808 | 3/3 |
| Compact | B selective | 0.784 | 0.518 | 0.518 | 0.518 | 0.528 | 3/3 |
| Compact | C family | 0.789 | 0.792 | 0.800 | 0.792 | 0.792 | 3/3 |
| Compact | D hybrid | 0.524 | 0.782 | 0.549 | 0.549 | 0.549 | 3/3 |
| FIFO | A individual | 0.732 | 0.897 | 0.752 | 0.752 | 0.752 | 3/3 |
| FIFO | B selective | 0.776 | 0.771 | 0.749 | 0.771 | 0.766 | 3/3 |
| FIFO | C family | 0.920 | 0.826 | 0.804 | 0.826 | 0.826 | 2/3 |
| FIFO | D hybrid | 0.747 | 0.856 | 0.860 | 0.856 | 0.856 | 3/3 |

The [separate pilot controls](data/known.csv) used the same inputs
and paired references. The best library calibration point, verified
gather-full, scored 0.875–0.914. The fastest generated FIFO pilot,
tested flat-mod-reverse, scored 1.042–1.053. All verified finalists
beat the respective pilot range. The best new designs were outside
the evaluator grid. The initial anchors remain unchanged.

![Median tested and verified quality and distinct verified workers](search.svg)

### Compaction

Every workflow reached robust improvement in all three sessions
by 120 s, with median verified ratios from 0.790 to 0.798.
Only 2D had done so by 60 s. Even its unchanged start reached
numerical parity at 30 s (0.996), illustrating the limits of that
criterion. A and C then plateaued. B and D each found the much
faster combination of fresh push and in-place writing in two blocks.
The four finalists using it ranged from 0.505 to 0.566 across all
placements. The fastest choice in block 1 came from a D candidate
outside its family. In block 2 it came from B. In block 3 both B and an
extended D family found it. This is evidence for the transformation,
with too few searches to favour B over D.

On random half-retained inputs, the 2B finalist's [class ratios](data/ratios.csv)
had medians of 0.283 unique and 0.418 with a snapshot, compared
with 0.724 and 0.871 for 2C. The clustered pair was almost the same
for both implementations (around 0.77 and 0.72). Sparse inputs
showed little advantage. The worst individual class at one placement
of the 3B finalist was 1.170. Prefix sampling and threshold tests
were performance heuristics. The proofs still cover arbitrary data
and fallback paths.

At 180 s B had a median tested score of 0.582 against 0.784 verified.
In block 3 the speculative adaptive worker had not yet qualified.
Repeating proofs and timings within budget closed much of the gap.
A tested choice may be slower on reserve than a verified one, since
they are nominated by separate minima on training data.

### FIFO

At 30 s the proven list starter was roughly 4.2 times the specialised
reference time. B already had a median tested ratio of 1.12 but
no verified delivery. At 120 s A and B each had three robust
improvements, C had two and D had none. D reached two by 180 s,
then all three. The 2D timeout retained a worker completed at 203 s.
C's remaining miss, 1C, reached parity at 180 s but its worst
aggregate remained 0.954. The other 23 final verified deliveries
across tasks all met the robust target.

Individual and selective medians differed by less than the 5% margin.
Neither won consistently. For example, 1D's batch shortcut gave
0.485 on the alternating class but 0.933 at high occupancy. D's
final queue choice came from a family in block 1 and outside it
in blocks 2 and 3. On compaction this split was reversed. Across
both tasks, D spent 128 summed submission seconds on family entries
and 107 on outside entries, excluding intervening authoring time.
One final tested worker, 1B FIFO's opaqueOp, never received an
identical verified fingerprint. Its ratio of 0.771 and the selected
proof's 0.776 are indistinguishable at this resolution.

![Verified histories by block and matched proof costs](individual.svg)

## 22.5c — More trials, better choices?

**Aim.** Separate the diversity of the implementations, the order in
which they were tried and the quality of the training choice. Use
first-placement results for comparisons requiring the larger pool.
These are retrospective diagnostics. The four-placement decisions
above remain the primary results.

**Diversity.** In compaction, C's 191 verified sources gave 122
different Solution C files, 101 linked fingerprints and 21 descriptive
5% performance bands. A's 39 sources gave 38, 38 and 14. For FIFO,
C's 167 sources gave 140, 109 and 36 against A's 41, 41 and 25.
The [counts](data/counts.csv) sum within sessions. Bands include
slow variants and noise. For example, at pad zero C had 86 distinct
verified compaction workers meeting 0.95, yet its best scores were
still near A's plateau. Merely counting improvements relative to a
baseline would hide this.

**Order.** In the [simulations](data/orders.csv) charge 137–192 s
up front for each C session's time outside successful submissions
through its last success. This includes design work done during the search.
Reorder the actual successful submissions with their observed costs.
The table gives the score of the best training choice after five
distinct workers. Random denotes the median of 256 seeded shuffles.

| Family | Observed order | Systematic by name | Random |
| --- | ---: | ---: | ---: |
| 1C compact | 1.005 | 0.803 | 0.789 |
| 2C compact | 0.771 | 0.778 | 0.778 |
| 3C compact | 0.779 | 0.796 | 0.801 |
| 1C FIFO | 1.342 | 1.146 | 0.954 |
| 2C FIFO | 1.777 | 2.202 | 0.842 |
| 3C FIFO | 0.897 | 0.922 | 0.825 |

Random order was ahead early on FIFO. It could start with a late
specialisation before trying the slow list starter. By 20 distinct
workers the observed and shuffled medians were within 5% in five
of six sessions. At 300 s the whole realised pool fits by construction.
These controls cannot sample missing members of an incompletely
explored family. They also assume later discoveries were available
at the outset. They measure order conditional on the pool and do
not establish a better live search policy.

**Selection.** The best verified result in hindsight at pad zero
beat the final nomination by over 5% in three of 24 sessions.
In 3C FIFO, okfuz scored 0.736 versus 0.810 for okfuzi. In 1C FIFO,
a0100111 scored 0.862 versus 0.954 for a0100100. In 3A compact,
hits scored 0.771 against 0.820 for revb. The unselected alternatives
lack the four-placement check. A minimum over many noisy observations
can exaggerate the available gain. In particular, neither missed
FIFO alternative establishes a robust win.

**Costs.** At 30 summed submission-step seconds, the median verified
first-placement compaction scores were 0.779, 0.524, 0.796 and 0.529
in A–D order. FIFO gave 0.769, 0.802, 0.892 and 0.860. These
[secondary cuts](data/command-cuts.csv) omit the costs of deciding
what to try, and carry a finished search's result forward. They
preserve the main pattern. At the whole-turn level C used fewer
output tokens than A on both tasks while running far more checks.
The CLI supplied no checkpoint token breakdown. Equal-token
performance curves would require assumptions the records cannot test.

## 22.6 — Conclusions

1. **Dense verified exploration was affordable here.** Even after
   charging family preparation, C evaluated 2.66 times as many
   distinct verified workers as A. Most additional variants
   occupied an already explored performance range. The matched
   proof comparison gives little evidence of a large saving from
   abstracting six straightforward proofs alone.
2. **Changing the algorithm mattered more than sweeping its settings.**
   The largest gains came from combining two compaction algorithms
   and from leaving the queue pilot's array representation. B and
   D both found the adaptive combination. Neither workflow did so
   in every block. A's direct queue implementations remained
   competitive. No single workflow won both tasks reliably.
3. **Retain an escape from a declared family.** For another search,
   start with a small set of different algorithms, check that the
   generated workers really differ and reserve time to leave the
   family when scores flatten. Recheck close training finalists
   across placements before spending the remaining budget on more
   variants. These are follow-up hypotheses, not measured policies.
4. **For the next representation study**, carry forward the two
   observable costs of compaction, array copy paths and retained
   capacity. Compare a few already strong verified workers under
   matched ownership obligations. Measure the price of any new
   lowering controls against the ordinary source that produced
   identical linked code here.

The units of replication are three sessions per workflow per task.
They shared one host, one compiler configuration and the same class
distributions between training and reserve. The reserve varied lengths
and seeds. It did not test workload drift. The study supports a claim
about achievable exploration here, with limited evidence about the
relative success rates of the workflows on new programs.
