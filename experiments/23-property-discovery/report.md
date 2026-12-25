# Experiment 23 — Property discovery and constraint-guided optimisation

[Plan](../../experiment-23-property-discovery.md)

**Result.** In 69 fresh searches, the clearest benefit came from supplying a previous winner with its Lean proof. Against searches given only the starter, median final runtime fell by 31% on changed compaction and 13% on run-length encoding. Stable partition remained unresolved. Both groups needed 16 distinct measured workers in total to meet the target across nine searches each.

The two discovered rules detected costly failures in controlled examples. Neither fired during search. A separate stress test exposed a failure that both missed. Moving nine singleton runs to the front made all three adaptive encoders exceed the storage limit while preserving the exact result.

[Protocol](protocol.md) · [Finalists](final.svg) · [Search curves](curves.svg) · [Reproduction](reproduce.md)

## 23.1 — Discovery

**Aim.** Test whether independent readers of Experiment 22 can propose useful rules for unseen compaction implementations. Split the archive before asking for predictions.

**Split.** Use whole search sessions as the ancestry unit. Reserve 2C, 2D, 3A, 3B and 3D, spanning multiple independent loop families and adaptive implementations. Of 383 recorded attempts, 234 enter the discovery pool, 13 reserved attempts share linked fingerprints with discovery and are excluded, leaving 136 validation records including failures. Common idioms can still recur independently and the archive has no complete genealogy. Keep the two new computations out of discovery. The [split](data/split.csv) fixes membership of each overlapping sample. Agents see historical measurements, generated C and submissions without the report or the investigator hypotheses. The investigator has seen Experiment 22.

**Results.** Three fresh sessions delivered predictions in 111–113 s.
All three flagged writes on sparse rejection paths. Two identified
intermediate pair allocation even on rejection. One identified
repeated copying from aliasing, one branch choice under unconditional
stores, one generic index arithmetic and one capacity growth. See
[reader 1](data/discovery1.txt), [reader 2](data/discovery2.txt) and
[reader 3](data/discovery3.txt). Similarity between samples and shared
tooling limit what agreement tells us. The alias and capacity edits
were investigator experiments prepared independently during discovery.

**Decision before validation.** Take the first representative of each
of 77 distinct reserved worker fingerprints. Use the archived first
placement with fresh seeds and five measured pairs after warm-up.
Score slowdowns above 1.05 times the original filter and fold for each
long workload and ownership mode. Probe direct generated calls in a
separate build. Test four operational proxies per input on average,
with no claim of exact source classification.

- More than one array length of shared indexed writes, measured in
  copied slots.
- More than eight constructor allocations per invocation.
- More than half an input length of indexed writes on sparse data.
- More than three growth or sharing events on dense pushes.

Report base rates, fast violations and slow exceptions. Compare the
full reservation fused loop as a second reference where a design
can lose to a specialist while beating the original. Include the
historical 2A/6 and 2A/7 four-word loops as a separate matched
contrast for allocation. Leave branch and index predictions exploratory.

## 23.2 — Which mechanisms warrant testing?

**Aim.** Separate the consequences of a property violation from its frequency and usefulness as a predictor.

**Interventions.** [Four proved builds](mechanism.py) passed the external Lean gate and independent checksums. Moving only the tentative update of 1C/44 into the keep branch removes a destination reference increment immediately before the indexed store in generated C. Both linked loops still call the copy routine. On random half input the [probe and timings](data/mechanism.json) give the following observations. Times are medians of eight fresh-process trials after warm-up at one placement.

| Length | Eager copied slots, unique | Delayed copied slots, unique / retained | Eager / delayed µs, unique |
| ---: | ---: | ---: | ---: |
| 128 | 16,128 | 0 / 128 | 12.5 / 0.6 |
| 512 | 261,120 | 0 / 512 | 170.5 / 2.1 |
| 2,048 | 4,182,016 | 0 / 2,048 | 2,596 / 8.0 |

Requiring every write to be exclusive would exclude the successful retained case. The edit also avoids unused stores. The observed copy volume establishes a quadratic risk independently of their cost. Changing only initial reservation in 2B/9 from full to empty gave nine growth events at 2,048 and retained 1,022 rather than 2,048 slots. Timing differences were variable across ownership modes.

A fresh [matched four-word comparison](data/validation.json.gz) found 40,962 direct constructor calls versus four across four sparse inputs in 2A/6 versus 2A/7, with 5,201 pushes each. The intermediate pair version took 3.03 times the plain reference on sparse unique input versus 0.95 with separate state. On random half the corresponding ratios were 1.34 and 0.78. This comparison changes the way the state is threaded. Counts describe generated calls before native optimisation, not all heap activity.

**Validation.** All 77 unseen workers and three comparators passed the oracle. The [class table](data/validation.csv) counts repeated observations of the same workers across classes. Of 616 long worker/class pairs, 58 were slow against plain filter and fold. Neither excessive copy volume nor frequent constructor calls occurred. Both missed all 58 slowdowns. The mechanism results do not establish predictive coverage. Six of 154 sparse observations triggered the write rule. All six were slow, but it missed 42 others. Four of 154 dense observations triggered the growth rule. None lost to the ordinary reference and all four lost to the fused control. Advice to reserve a full output unconditionally risks over-retention.

**Transfer decision.** Freeze [two sampled limits](rules.py) before adapting the tasks. In each diagnostic invocation allow one input length of non-exclusive indexed write copy volume and at most eight direct constructor calls beyond the number of pair-valued output elements. Test the cost of preventing rare severe failures and intermediate allocations. The sparse rule applied in few designs and depends on output semantics. The growth rule reversed with the comparator. Leave both out, along with unisolated index and branch hypotheses. Neither selected rule guarantees speed. The checker observes only direct indexed updates and constructor calls in generated Solution C. Counts omit other modules, boxes, calls through different primitives and native transformations. An observed violation is a failure of this sampled policy only.

## 23.3 — Calibrate and freeze transfer

**Aim.** Check that all three workloads permit multiple proof attempts
and that checker failures can be distinguished from wrong programs.

**Results.** The [baselines](data/pilot.json) passed external proof
and independent oracle checks. The [negative controls](data/controls.json.gz)
rejected a proof gap, a weak theorem and an incorrect result. The
sampled checker detected both the eager copy and the pair-building
loop and admitted the delayed update. The run-length reference makes
calls into Spec. Its zero direct constructor count is a concrete blind
spot. Keep the check scoped to generated Solution calls.

Three [unscored 90 s sessions](data/calibration/) reached their first
eligible proof in 13 s for compaction with the old winner, 12 s for
partition with feedback and 35 s for run encoding with no evidence.
Each delivered at least five eligible verified submissions but all
three exhausted the deadline, so their final token totals are missing.

**Decision.** Use a 135 s hard budget and suggest finishing by 118 s.
Retain a proved starter in all arms. Use a common sparse storage
objective and the two frozen sampled limits. The first training
and reserve seeds are multiples of eight, making the first five
invocations the sparse or long-run batch. The [protocol](protocol.md)
and [manifest](data/plan.json) fix the conditions before dispatch.
Omit the optional combined arm. Use six extra independent sessions
for wording on partition.

## 23.4a — First transfer block

**Aim.** Compare all seven evidence arms once on each task and
check the transfer workflow with the two extra framing sessions.
All 23 sessions completed with an eligible proof. Counts below
include repeated workers and both framing sessions.

| Task | Attempts | Measured | Proved |
| --- | ---: | ---: | ---: |
| Changed compaction | 65 | 53 | 43 |
| Stable partition | 84 | 68 | 55 |
| Run encoding | 55 | 47 | 42 |

**Results and decision.** No completed measurement exceeded the
training capacity limit. Neither live checker arm reported a
violation. Every agent was told the capacity objective and could
adapt. The old-winner agent in compaction tried reducing sparse
reservation, while giving the measurement file did not ensure it
was explicitly opened on every task. Keep the next two blocks and
the rules unchanged. Check all arms offline for violations and
do not use training timings to rank methods.

## 23.4b — Second transfer block

**Aim.** Repeat with fresh sessions, including independent
positive and negative descriptions on partition.

| Task | Attempts | Measured | Proved |
| --- | ---: | ---: | ---: |
| Changed compaction | 62 | 50 | 47 |
| Stable partition | 80 | 63 | 55 |
| Run encoding | 54 | 42 | 40 |

**Results.** All 23 delivered eligible proofs again. No training
storage violation or live resource warning occurred among successful
submissions. In partition both framing sessions combined a single
traversal and separate pushed arrays. Both encountered proof work
on index arithmetic. The first two prior-source partition sessions
each described reusing the previous machine-index loop. Neither
of the two measurement-table sessions on run encoding queried the
file by name.

**Decision.** Finish the third block unchanged. Distinguish the
effects of assigning information, actually consulting it and
reusing it. A low rate of observed violations limits the power
to distinguish advice, feedback and enforcement.

## 23.4c — Complete the search histories

**Aim.** Close the third independent block and assess who actually
received and used each form of evidence before scoring the reserve.

| Task | Attempts | Measured | Proved |
| --- | ---: | ---: | ---: |
| Changed compaction | 58 | 48 | 43 |
| Stable partition | 75 | 62 | 50 |
| Run encoding | 71 | 48 | 44 |

**Results.** All 69 scored sessions completed within 135 s. Every
session had a storage-eligible proof at 60 s. Across the 63 main
searches, 437 submissions passed training and 383 included proofs.
The six framing searches contributed 44 and 36 respectively. The
other 123 submissions failed source elaboration. Only the common
storage budget rejected a successful submission. The reserve
attempt in 3F1 partition used 43,087 slots for 15,314 live words.

The [assigned packets](launch.py) added 6,889 bytes for B's
previous winner and 28,504 bytes for C's measurement table, on
top of each prompt. All nine B sessions named the file in a command
versus seven of nine in C. The two missing queries were both on run
encoding. Command counts do not establish how much was read. Keep
these sessions in their assigned arms. D and E received short
inline descriptions. F1 and F2 received the exact E statement with
the same live diagnostic, advisory in F1 and binding in F2.

**Decision.** No live warning fired in 120 measured F1 and F2
submissions. The agents knew their policies in advance. No
candidate reached the point of a distinct enforcement decision,
so neither a benefit nor a cost from actual rejection can be
estimated from these sessions. Keep the assigned comparison, check
all submissions on the reserve, and count any useful alternatives
the checker would have excluded.

## 23.5 — Cost of retaining and using evidence

**Aim.** Compare actual work under a fixed allowance, then ask
whether the savings could recover the cost of creating the evidence.
The [session ledger](data/effort.csv) records inference per turn and
the [submission ledger](data/commands.csv) records observed phases.
The 63 core sessions totalled 7,776 elapsed session seconds, 187,515
output tokens and 1,167 seconds inside recorded submission steps.
Of these, 238 s went to source elaboration, 304 s to external proof
checks, 379 s to harnesses and native builds, 236 s to the diagnostic
builds and probes, and 10 s to native training and tests. Times are
summed wall intervals. Parallel sessions overlap.

| Packet | First eligible proof, median s | Attempts | Measured | Proved | Output tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · starter | 28.3 | 73 | 56 | 48 | 27,627 |
| B · previous winner | 25.7 | 81 | 67 | 63 | 26,090 |
| C · data | 27.1 | 76 | 62 | 51 | 26,663 |
| D · explanation | 32.2 | 86 | 71 | 60 | 25,804 |
| E · property advice | 21.7 | 83 | 61 | 56 | 27,238 |
| F1 · feedback | 18.5 | 72 | 60 | 54 | 27,169 |
| F2 · enforcement | 26.0 | 77 | 60 | 51 | 26,924 |

Each row covers nine searches. First proof includes unchanged starter
submissions. All sessions could submit the starter's proof immediately.
Differences here have limited value without the performance objective.
The capacity probe was common to everyone. Its build and execution
together cost 32.7 s in E. The corresponding combined capacity and
resource diagnostics cost 32.7 s in F1 and 32.2 s in F2. This is
an arm comparison with different submissions, insufficient to resolve
the marginal cost of the two extra counters. The six framing searches
cost a further 738 session seconds and 18,055 output tokens.

**Preparation.** The archive already existed. The seven historical
searches in the discovery pool originally used 1,997 session seconds
and 54,957 output tokens. Recreating all twelve historical compaction
searches including the validation groups would add up to 3,430 s
and 93,496 output tokens at their recorded costs. These are nested
totals. Neither includes the full cost of the original evaluator or
independent reserve. The three new discovery turns used 335 summed
seconds and 10,068 output tokens. Fresh validation took 28.5 s on
the existing binaries. The three calibration sessions used a further
270 s. Charge these shared costs once to the study. They supply no
free implementation or historical proof in A or C–F.

Use the [cumulative ledger](data/cumulative.csv) for equal-budget
comparisons through compaction, partition and run encoding in that
order. Each row adds three fresh sessions, with the full deadline
charged to each miss. The order is for accounting only. No session
received a prior transfer attempt. The CLI exposes no direct cost
of reading or reasoning about a packet. Investigator time for
packaging, instrumentation, task adaptation and interpretation was
not independently metered. The original archive cost and discovery
turns bound what can be said about payback. There is no measured
all-in break-even point.

## 23.6a — Independent reconstruction and resource checks

**Aim.** Rebuild the same source, repeat external proofs, and look
for the selected failures under every information condition.

**Results.** Independent Lean replay accepted all 419 submitted
proofs from the successful pool. All 481 generated Solution C files
matched training. After pooling sessions there were 102 distinct
linked fingerprints for compaction, 79 for partition and 109 for run
encoding. The [replay records](data/replay/) include fingerprints,
source identities, axiom checks and the counters for each
class. The linked comparison covers surviving Solution functions.
It is sensitive to names and misses work in imported modules.

No worker in any arm exceeded either sampled limit on the first
reserve seed. Twenty-three compaction submissions entered the copy
path. None copied more than one input length per call at the observed
indexed stores. Partition and encoding had no such observed copies.
The only reserve storage miss was the same partition attempt already
over budget in training. It retained 85,936 slots for 30,551 live
words. No final selection failed the storage objective.

| Task | Finalists | Distinct workers | Linked bytes | Sparse or long-run slots | Starter slots |
| --- | ---: | ---: | ---: | ---: | ---: |
| Compaction | 21 | 21 | 633–2,865 | 564–974 | 630 |
| Partition | 27 | 17 | 998–2,192 | 38,188–61,107 | 41,580 |
| Run encoding | 21 | 21 | 913–2,895 | 510–1,034 | 505 |

These are verified finalists, including both framing arms on
partition. The live totals over five short-lived outputs were 468
words, 30,551 words and 505 runs respectively. Capacity sums model
retaining the batch. They do not measure peak usage. Instrumentation
counts direct generated events and can miss library work. For
example, the encoding starter's 23-byte entry point calls the list
implementation in Spec. The initial layout check moved only the
wrapper. Before reserve timing, move the linker pad ahead of Spec
for encoding and check both imported helpers and the wrapper.

**Conclusion.** Both rules detected their designed failures in
calibration. Neither discriminated between live search results.
This study cannot establish that a hard constraint preserved a
better result than a warning. It can still compare the effects
of receiving different evidence before generating code.

## 23.6b — Did the knowledge transfer?

**Aim.** Separate better verified results from fewer experiments needed to reach a modest objective. Use the training choices as frozen, including any change of mind as a search progressed.

![Verified finalists and placement ranges by block](final.svg)

Each point represents an independent session. The [individual results](data/sessions.csv) include the six extra partition sessions. The [paired timings](data/pairs.json.gz) cover 481 submissions, including 271 selected at one or more checkpoints for four placements. Each placement gets a warm-up and seven shuffled pairs with the starter. This took 131.7 s for 10,352 pairs on CPU 4. The independent rebuild records add 1,267 summed worker seconds. See the [reproduction guide](reproduce.md) for dependencies, identities and checks.

**Results.** The first three columns below give median final verified time relative to the starter over three blocks. Lower is better. Each session contributes the median of its four placement scores. Each score gives equal weight to eight classes by taking the geometric mean of their paired median ratios. The last three columns sum work across **nine** searches up to the first verified choice at least 5% faster at every placement and within the storage limit. Checkpoints at 30, 60, 90 and 135 seconds make these coarse elapsed times. Attempts include failures and repeats. Workers count distinct measured implementations within a search.

| Information | Compaction | Partition | Runs | Seconds to target | Attempts | Workers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · starter | 0.685 | 0.642 | 0.211 | 450 | 25 | 16 |
| B · previous winner and proof | **0.476** | 0.639 | **0.183** | 390 | 24 | 16 |
| C · measurements | 0.672 | 0.658 | 0.219 | 450 | 23 | 16 |
| D · explanations | 0.748 | 0.645 | 0.210 | 480 | 31 | 19 |
| E · property advice | 0.675 | 0.643 | 0.210 | 450 | 27 | 17 |
| F1 · feedback | 0.683 | 0.646 | 0.211 | 510 | 30 | 19 |
| F2 · enforcement | 0.742 | 0.638 | 0.214 | 570 | 36 | 20 |

All 69 final choices met the objective. This leaves little room for any intervention to improve success rates. A fast aggregate can also hide a regression. At least one class at one placement exceeded 1.05 times starter time for 20 of 21 compaction finalists, two of 27 partition finalists and none of 21 encoders. The worst ratios were 1.345, 1.146 and 0.504 respectively. The large encoding gains include replacing the starter's list conversions.

![Quality by elapsed time and distinct measured workers](curves.svg)

The [curves](data/aggregate.csv) are conditional on delivery. At 30 s the numbers of available proofs in table order were 5, 5, 5, 4, 8, 6 and 5 out of nine, including starter proofs. Only one search reached ten distinct workers. Late points on the worker axis compare selected survivors. A tested nomination can have a different reserve score from a verified one because training decides both. These curves show what a user could have received at a checkpoint.

**Comparisons.** Use the [within-block contrasts](data/contrasts.csv). Require at least a 5% lead at all four corresponding placements to call a difference. The ordering reversed at least once in 108 of 192 comparisons. Excluding eight of 1,932 measured finalist pairs for sibling activity shifted the median score by at most 0.0012 and changed no success classification.

- **Reuse on compaction.** B beat A and E in all three blocks. All B agents adapted the prior winner to avoid reserving the entire input for sparse output. By 30 s all three had verified results with a median ratio of 0.494. One C search reached 0.620 by the end. Neither the table nor either form of prose led consistently to the previous winner's result.
- **Transfer to partition.** B reused the machine-sized index loop and proof structure. Its median time to target was 30 s against A's 60 s. All three final A–B contrasts were unresolved. Two separate output arrays and a fused traversal were also readily discovered without a worked example.
- **Transfer to encoding.** B beat A in every block and E in two. A and B both typically needed 60 s and two workers to hit the modest target. All three B finalists estimated output capacity from a prefix. This was also possible without the winner, as the first E finalist shows. The comparison bundles the example, its proof and any ideas suggested by reading them.
- **Advice and enforcement.** Across nine comparisons per pair, E beat A once, C twice, D once and F1 once. All other comparisons in those four pairs were unresolved. So were all nine F1–F2 comparisons. No diagnostic caused a repair or blocked a measured submission. Ignoring the extra gate gives the same choices. The higher total seconds in F2 cannot be attributed to rejection. The trial has no evidence about how agents respond to an actual resource warning.
- **Negative knowledge.** Partition medians were 0.636 with mistakes to avoid and 0.642 with positive guidance. Both typically needed 60 s and two workers. All three contrasts were unresolved. Both groups found single-pass loops with separate outputs and neither repeated the targeted failures. This comparison tests wording in a setting where those failures were already rare.

**Conclusion.** Giving the example improved final quality on one of two new computations and on the original problem. The equal A and B worker totals give little support for finding a satisfactory answer with fewer experiments. The property statements alone did not consistently accelerate search or improve the result. Three repetitions on one host give descriptive comparisons. The tasks share a runtime, toolchain, starter style and synthetic generators. A fresh CLI thread and directory provide procedural separation. They cannot establish independence of model knowledge. The investigator knew the archive. Session grouping and duplicate removal only approximate independent implementation ancestry.

## Follow-up — What transferred to the encoders?

**Aim.** Test whether the choice of initial capacity mattered and how far the decision travels. These are post-study diagnostics. They did not affect nominations, the main comparison or the property selection.

**Matched change.** Keep each of the three B loops and replace only its initial reservation with 64 slots. Recheck the proofs, rebuild and compare directly on eight fresh seeds at four placements, including one warm-up. The [96 pairs](data/ablation.json.gz) include the same output and snapshot checks as the main study. The [results](data/ablation.csv) give the following ranges across placements. Lower favours the adaptive original.

| Encoder | Adaptive / fixed time | All singletons, unique input | All singletons, retained input |
| --- | ---: | ---: | ---: |
| 1B | 0.810–0.914 | 0.318–0.344 | 0.924–0.981 |
| 2B | 0.827–0.945 | 0.314–0.365 | 0.945–1.004 |
| 3B | 0.809–0.934 | 0.314–0.352 | 0.929–0.941 |

The aggregate improved at all twelve placements. The largest effect was on unique inputs where every word became a run. In the separate probe the two such invocations took the growth or sharing path 14 times with fixed reservation and zero times with adaptation. The retained case gained much less. Some other classes lost up to 28%. The change measures the complete reservation decision, including prefix inspection and any consequent changes to lowering.

**Counterexample.** The benchmark has regular runs. Even the generator that tests the low two bits of the recurrence changes value periodically. A few words can be very informative. The [stress test](stress.py) builds five arrays each containing 100 runs of length 61 and nine singletons. Move just those singletons from the end to the front. Inputs have the same values, length and number of runs across the two orders. Both binaries for each implementation check the exact output against the specification.

| Slots over five results | Singletons last | Singletons first |
| --- | ---: | ---: |
| Three adaptive encoders | 640–670 | 30,545 each |
| Same loops with 64 initial slots | 650 each | 650 each |
| Limit for 545 runs | 1,795 | 1,795 |

All three adaptive implementations reserved space for every input word after seeing the unusual prefix. The [recorded counters](data/stress.json.gz) show why knowing the number of runs is insufficient to predict capacity under this policy. A correct encoder can exceed a storage objective by a factor of 17. The public budget covered a particular batch. This test extends the same formula to a different batch. It does not invalidate the original scores.

**Conclusion.** The previous winner offered an example of sampling a prefix to select an algorithm. The new implementations sample a prefix to allocate storage. Giving the example and seeing that decision recur is suggestive. The matched test establishes a performance consequence of the decision. It cannot establish which part of the packet inspired the agents. Retain the counterexample with the implementation.

## 23.7 — What should Darlington keep?

**Aim.** Identify properties worth preserving, the appropriate way to check them and the implications for representation work.

| Observation | Transfer and limits | Recommended treatment |
| --- | --- | --- |
| Repeated copying across indexed writes can dominate a loop. | The matched alias edit removed quadratic copying. One legitimate snapshot copy survived. No unseen validation or transfer worker exceeded the sampled limit. | Retain both examples and an optional copy-volume probe. Ordinary Lean can shorten the lifetime of an alias. Requiring exclusive ownership at every store would rule out useful callers. |
| Per-iteration tuples can cost more than the traversal. | The paired state experiment showed a large cost. Passing separate arguments sufficed. Direct counts miss imported work and encoding must allocate result pairs. | Keep the explanation and diagnostic as a warning. A general allocation ban would conflate results with temporary state. |
| Sparse rejected writes sometimes predict slow compaction. | Six hits, 42 misses. Partition has to emit both sides. | Retain the workload and counterexamples. Apply the test only where a rejected word need not be stored. |
| Reservation can avoid growth at the cost of retaining excess capacity. | A useful encoding policy passed the original budget but failed on a permutation. Capacity is directly observable even when the allocator is hidden. | Keep the capacity objective separate from correctness. Check contrasting orders whenever storage matters. For a universal requirement, specify a bound and justify the implementation's growth behaviour first. |
| Index width and branch choice appeared in discovery. | Successful programs used machine indices, but this study did not isolate their effects. | Keep as leads for matched tests. No enforcement. |

**Scope and deviations.** The common capacity objective gave even A a resource signal. C received 224 rows of coarse measurements. Reading them consumed the same short budget as implementation and proof. The result concerns that delivery format. We found no changed supplied files, repeated session identifiers or flags in the command and source screen. The [frozen schedule](data/plan.json) ran the two framing sessions alongside compaction and partition in each block. The protocol prose incorrectly names compaction and encoding. The schedule was followed throughout. Unique and retained classes have equal score weight, with two unique and three retained calls per long class pair. This varies the batch mix without testing a range of ownership frequencies.

**Recommendation for [Experiment 24](../../experiment-24-typed-low-level.md).** Keep the worked source and proof alongside a short account of when the decision fails. Start with the alias pair and the capacity counterexample as tests for an existing toolchain. Ask whether one can express a linear bound on copied elements while allowing a snapshot, or bound retained space independently of input order. Check how a proposed guarantee connects to generated operations, including calls across module boundaries. Compare it with ordinary Lean and the external probe. A reason to add representation support would be a recurring costly failure that agents struggle to prevent and a checker can reliably distinguish from valid alternatives. Neither sampled rule met that standard here.
