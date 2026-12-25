# Experiment 21 — Direct verification versus verified derivation

[Plan](../../experiment-21-verified-development.md) · [Reproduction](reproduce.md) · [Cost curves](results.svg)

**Finding.** Having both checked branches cut mean integration time
from 73.1 to 34.9 seconds across 16 histories. Building those branches
solely for the final result would cost more. Over six deliveries,
verified derivation took 368.8 seconds to reach the checks, compared
with 295.3 for direct verification. Every first verified delivery
met the native target. Agents reused local proofs extensively, but
none chose the evaluator's fully generic store interface up front.

## 21.1a — Calibrate full development and maintenance

**Aim.** Exercise four workflows on a [different data structure](pilot/Spec.lean)
before setting queue budgets. Each pilot implemented a stack, then a
fresh continuation adapted that developer's file to pop up to n entries.
The contract describes only the final contents. The first release
removes at most one entry per request. All eight turns used the
[common instructions](prompt.txt) and a 150 s ceiling.

**Results.** All eight proved their contracts under the [external
checker](Check.in). First verified stack snapshots took 21.8–37.9 s.
The two workflows requiring references saved checked reference drafts
after 12.4 and 13.1 s. The batch updates passed in 19.2–39.7 s and
used array truncation. All four forecasts anticipated reusing the
reversed array invariant. Two forecasts and edits landed in the same
poll. Separate commands will make their ordering easier to observe.

**Decision.** Keep a batch branch for the queue with a separate score.
Allow 180 s per queue delivery, including forecast and local checks.
The main tasks add circular addressing, per-operation replies, final
contents, several physical stores and proof obligations on arbitrary
traces. Keep four blocks. No pilot outcome enters the main comparison.

## 21.1b — Can both axes change independently?

**Aim.** Verify each realisation before assigning work, determine
whether the study can distinguish bad changes and establish runtime
controls. The [list relation](tickets/Old.lean) describes observable
replies and the final FIFO. The [revision](tickets/New.lean) replaces
the oldest item on full at positive capacity. The [control](control.py)
uses a store law and an address law. The same queue proof template
covers a flat array, two blocks with an odd tail, and masked indexing
with general fallback. The full-queue case uses the existing pop and
push arguments and a new address equality.

**Results and decision.** All six contracts and the grouped control
checked. Negative controls rejected gaps, weakened claims, extra
axioms, stale full behaviour and invalid eligibility. The separate
[mask trace](data/validation.json) used the helper only at the six
tested positive powers of two. All seven compiled controls matched
the Python oracle. Freeze the [rules](protocol.md) and
[assignments](data/freeze.json). Keep control code, the evaluation
workloads and future changes outside the session directories.

## 21.2 — Price the first verified delivery

**Aim.** Measure development from a common relational contract. A
builds directly. B verifies a reference before independently building
an efficient implementation. C uses verified derivation, choosing
which steps to retain. D is free to choose. The prompt requires B
and C to compose a reference theorem and an equivalence. Beyond
that, agents design their own abstractions. No one sees the controls.

**Results.** Each of the 16 initial histories produced a passing
proof and a checked final source. The table gives arithmetic means
in seconds from launch over four histories per arm. The reference
column uses the first separately checked reference. Executable is
the first observed compiling file with the target definition.
Verified includes the external theorem check on the captured source,
timed at capture. Turn includes later changes and local training.

| Workflow | Reference | Executable | Verified | Turn |
|---|---:|---:|---:|---:|
| A · direct | — | 30.6 | 76.7 | 128.0 |
| B · reference | 16.2 | 36.5 | 73.6 | 131.2 |
| C · derivation | 17.6 | 46.0 | 97.1 | 154.9 |
| D · free | — | 29.7 | 76.1 | 146.1 |

All D submissions proved the contract directly. B and C both used
their checked reference and bridge. Their implementations converged
on a list model and a concrete array simulation. Some wrote separate
lemmas for the live prefix and queue transitions. None initially
proved a queue theorem parametric in an arbitrary store, as the
evaluator did. The four histories per arm are small samples of
workflows with substantial overlap.

**Decision.** Follow every branch. C starts 20.4 s behind A to first
verification. B has already absorbed its reference work in the
mean time to that gate. The separate reference intervals are measured
work, not the marginal effect of supplying a reference. Initial
implementation, invariant design and proof often overlap. The
interval after the first executable includes other work and cannot
be attributed wholly to proof discovery.

## 21.3–4 — Two independent changes from the same baseline

**Aim.** Change just the physical store or just the full-queue policy.
For each history, start fresh sessions with the identical final flat
file. Preserve previous releases as independently buildable snapshots.
Ask each maintainer to predict the consequences before editing.

**Results.** All 32 forecasts preceded the first edit. All 32 changes
passed at first success and at handoff. Times below use the same
units and denominators as the initial delivery.

| Workflow | Blocked verified | Blocked turn | Overwrite verified | Overwrite turn |
|---|---:|---:|---:|---:|
| A | 51.5 | 86.6 | 37.3 | 64.4 |
| B | 64.5 | 99.9 | 36.5 | 63.3 |
| C | 67.5 | 111.7 | 46.5 | 76.4 |
| D | 54.2 | 87.3 | 36.1 | 68.3 |

The inherited flat file still proved the blocked ticket's public
contract in **16/16** histories. Its storage was wrong for that
ticket. Reviewing the split, two arrays and offset updates is
essential. Exclude those inherited drafts from both gates.
The original proof failed to compile against the overwrite contract
in **16/16** histories. Its rejection case was invalidated.

Across the 16 baselines we tracked 167 named source theorems reached
through proof bodies. Comparing each handoff with its first successful
child, 95 declarations had identical normalised source after the
storage change and 143 after the policy change. With a stricter test
of matching Lean term fingerprints including local dependencies, 73
and 112 survived respectively. Every history retained some material
on both branches. These are descriptive counts, sensitive to lemma
granularity, elaboration and naming.

* **Storage.** As forecast in 1B and 1C, all eight B/C reference
  theorems retained matching dependencies. All eight bridges needed
  changes. In 1C the simulation script `Ring.run_eq` survived word
  for word, but elaborated against a different state type. Push and
  pop needed adaptations. The initial proof had no generic store
  parameter to instantiate. A's 1A also kept the request induction
  script while changing the state invariant and updates.
* **Operations.** In 1C, the forecast correctly identified push with
  room, pop and collection as reusable. A new eviction lemma joined
  them. Both the model proof and simulation changed. The eight B/C
  bridges retained their terms but depended on revised code or
  lemmas. Even all 16 final `answer` scripts survived this edit,
  despite the failure of every unedited baseline.

**Conclusion.** The two changes preserved different arguments.
The clearest boundary was between the list reference and the
concrete simulation. Most of the latter still knew the representation.
Reusing an entire reference proof did not make the blocked delivery
cheaper than direct verification here. The next test is whether
maintainers can combine the changes cheaply when both files exist.

## Separate controls — Combined delivery and grouped requests

**Aim.** Price a single combined delivery without access to either
branch. Separately try a change whose meaning is already captured
by the existing operations. Each control starts from the final
flat file. Neither contributes to the primary cumulative cost.

| Workflow | Combined verified | Combined turn | Grouped verified | Grouped turn |
|---|---:|---:|---:|---:|
| A | 71.7 | 123.2 | 40.1 | 133.2 |
| B | 71.9 | 125.1 | 53.7 | 115.7 |
| C | 80.0 | 127.5 | 68.6 | 134.8 |
| D | 68.7 | 120.6 | 51.2 | 107.2 |

**Results.** All 32 passed, with forecasts before editing. Across
arms, developing the combined change took 73.1 s to first verification.
The two single changes already cost 59.4 + 39.1 s before integration.
The cheaper route so far supplies two fewer releases.

The [batch specification](tickets/Batch.lean) expands each drain
into individual attempts. After exhaustion each further attempt
reports failure. All 16 first batch proofs used the supplied flat
`answer` through their proof bodies. In 2A the forecast anticipated
both a simple composition and a specialised loop. The first succeeded
in 15.0 s. The maintainer then implemented a loop without expanding
the requests. The turn lasted 142.9 s. The other 15 first solutions
already used grouped workers.

**Decision.** Distinguish the cost of reaching a correct composition
from the cost of developing an alternative. Time both 2A versions.
Use exactly the same blocked overwrite executable as the control
for both routes to the combined delivery.

## 21.5a — Is integrating two checked changes cheaper?

**Aim.** Reach the same blocked overwrite contract as the combined
control. Start from the revised flat file with the original baseline
and verified blocked sibling available. All 16 pairs had two
successful parents. No repair of a failed parent was required.

| Workflow | Merge verified, s | Direct combined, s | Incremental saving, s | All four releases, s | Baseline and combined, s |
|---|---:|---:|---:|---:|---:|
| A | 32.3 | 71.7 | 39.4 | 197.8 | 148.4 |
| B | 35.2 | 71.9 | 36.7 | 209.7 | 145.5 |
| C | 41.1 | 80.0 | 39.0 | 252.2 | 177.1 |
| D | 31.0 | 68.7 | 37.7 | 197.4 | 144.8 |
| Mean | 34.9 | 73.1 | 38.2 | 214.3 | 154.0 |

**Results.** All 16 integrations passed and saved time to first
verification, ranging from 24.8 to 55.0 s per pair. Full turns also
favoured integration in all 16 pairs, averaging 64.3 versus 124.1 s
and 1,500 versus 3,756 output tokens. Including construction of
the flat queue and each branch once, the full-turn totals averaged
368.9 versus 264.2 s. This comparison includes additional reading
and context for the integrator. Direct combined changes ran in an earlier
wave, so time trends in the service are a possible confounder.

In 1A the maintainer forecast reuse of the blocked read and write
proofs and a change to overwrite. The merged `Fits.overwrite`
takes the blocked pop proof, shows that after advancing the head
the new tail is the old head, then uses the blocked push proof.
This adapts the flat overwrite result. The arithmetic survived.
Across histories the first successful merges introduced no new
detected theorem names beyond those in their inputs. All required
some editing. In 3D it was concentrated in `run_valid`.

**Conclusion.** The savings are useful when both intermediate
releases are wanted or already exist. If only the endpoint matters,
the extra two releases cost more than the merge saves. Direct and
free workflows benefited as well. This is evidence for the value
of related working proofs, with little separation by assignment.

## 21.3 continued — A different address calculation

**Aim.** Return to flat storage, taking both the blocked file and
the earlier flat release. Use a mask for positive powers of two and
keep the fallback correct even at zero. Account for this as step
three, independent of the policy branch.

**Results.** All 16 passed. Mean seconds to a compiling target with
dispatch and fallback were 39.1. The first compiling snapshot with
`maskDomain` averaged 46.8 s. It preceded verification in 13 histories.
Mean verified times were 59.2, 61.4, 66.5 and 53.9 s for A–D.
These are overlapping development milestones. The agents typically
wrote the fallback with the specialised path. Timing each part as an
independent task would require a different assignment.

Fifteen delivered guards compared capacity with a power of two
computed using `log2`. 2B used a nonzero test and
`c &&& (c - 1) == 0`. Each proved the domain equivalence. For
example, 1D reduced the mask to a modulus and used the bound on
head plus offset to justify the fallback's single subtraction.
Offset one must still work at capacity one. We checked use of the
helper separately, including on neighbouring ineligible capacities.

**Evaluator correction.** In 15 of the 21 checked drafts, inserting
logging directly into the helper broke simplification in proofs that
unfolded it. The [retry](retrace.py) keeps the mathematical definition
intact and changes only the implementation in the trace copy. Keep
both probe results. All 21 showed use on precisely the eligible
tested capacities. The external proof check and native build use
the original submitted source. This finite trace checks execution
on these inputs. It cannot prove universal dispatch behaviour.

**Conclusion.** Block layout proofs became obsolete, as forecast
in 1A. That maintainer retained the argument about live slots but
changed the slot lemmas to carry the mask decision. Across histories
only 60 of 167 tracked flat theorems matched through local dependencies,
compared with 167 for the grouped extension. In 3C the more general
slot bound also handled advancement, eliminating `advance_bound`.
The general queue strategy survived more often than individual
proof terms. Propagation can now test whether the domain argument
survives another policy change.

## 21.5b — Propagate overwrite to masked storage

**Aim.** Give each maintainer the blocked overwrite queue plus
the earlier flat, policy, blocked and masked files. Find which
parts of the revision transfer and recheck the retained family.

**Results.** All 16 ports passed, in 40.6 s on average, close to
39.1 s for changing the original flat queue. The means for A–D
were 38.4, 40.1, 50.1 and 33.8 s. The first verified file was the
final file in every port. All 16 passed dispatch checks, 11 with
the same probe correction as above. Fresh replays of all 96 final
family members and 32 controls reproduced the contracts and proof
dependencies. The archive retains separate files per release. A
change does not automatically propagate through a shared module.

All 16 eligibility proofs matched the earlier masked version through
their dependencies. All eight revised B/C reference proofs likewise
matched the operation branch. The interface between them still
mattered. In 1A the forecast expected the wrap lemmas to survive,
but `slot_next` had to cover offset **equal** to capacity for the
eviction proof. In 2A, `advance` supplied a similar property. In
1C the eviction script transferred from the policy branch as
forecast. The simulation needed adaptation.

**Conclusion.** The independent arguments were genuinely reusable
in specific places. The concrete overwrite simulation still took
work for each representation. Across first accepted integrations,
162 of 217 tracked blocked results matched through dependencies.
Across ports, 143 of 205 masked results did. These counts overlap
with the other supplied parents. The separately authored evaluator
shows a store-parametric proof is possible. It enjoyed advance
knowledge of all tickets and is outside the workflow comparison.

## 21.6 — Did proof reuse pay for construction?

**Aim.** Count the six primary deliveries exactly once per
history. Charge the reference, invariants and failed attempts from
launch. Compare first observed success with all work actually done.
The [protocol](protocol.md) fixes budgets and treatment of failures.
See the [reproduction guide](reproduce.md) for field definitions.

| Workflow | First verified by block, s | Mean, s | Full turn sum, s | Output tokens | Uncached input | Cached input |
|---|---|---:|---:|---:|---:|---:|
| A | 278, 325, 294, 284 | 295.3 | 522.9 | 14,412 | 106,657 | 1,500,260 |
| B | 327, 331, 292, 295 | 311.1 | 533.2 | 14,301 | 104,773 | 1,587,071 |
| C | 354, 358, 397, 367 | 368.8 | 604.2 | 15,976 | 110,653 | 1,942,148 |
| D | 287, 301, 275, 278 | 285.2 | 527.5 | 14,766 | 106,060 | 1,527,174 |

All columns after the individual blocks are means per history.
Use [individual histories](data/history.csv) and [paired estimates](data/cumulative.csv)
for unrounded costs and counts. Positive savings are relative to A.

![Cumulative time to both gates, full delivery time and marginal verification costs](results.svg)

**Time.** B initially led A by 3.1 s to verification and fell
behind at step two. C's initial deficit of 20.4 s grew to 73.4 s,
with higher total time to verification in all four blocks. D led
narrowly at step one, fell behind at two and regained the lead
at three, finishing 10.2 s ahead on average and ahead in three
blocks. No alternative beat A on mean cumulative full turn time
at any step. The small A, B and D differences warrant caution.

**Inference.** B used slightly fewer output tokens at step one,
lost the advantage at two and recovered it from three on. Neither
C nor D recovered on output. On uncached input, B moved ahead
at two, D only at six, and C lost an early advantage at three.
All used more cached input than A throughout. The counters cover
whole turns. The CLI provides no split at first verification or
at the first reference. No token prices are assumed.

**Proof and evaluation costs.** The intervals from compiling
executable to first verification sum to 83.7, 89.6, 155.3 and
74.9 s per history for A–D. Some drafts contained proofs and
executable changes together. Zero observed interval does not mean
zero proof effort. C saved 46.25 snapshots per history including
handoffs, A saved 25. Replay of captured drafts averaged 17.9,
23.6, 37.8 and 17.3 s. Only D finished ahead of A on this measure,
first crossing at step two and staying ahead from step five.
Native builds averaged 15.9, 15.7, 15.5 and 15.1 s respectively.
B first crossed at three and stayed ahead from five, C from two,
D from one. These small build differences reflect the number of
accepted drafts and concurrent load. Treat them as evaluator costs.

Across all 128 queue sessions, 12,699.8 summed agent seconds occupied
1,339.6 elapsed seconds, with up to 12 concurrent sessions. All
finished within budget, all recorded training commands and all 112
forecasts preceded edits. The 96 primary turns accounted for 8,750.8
seconds and 237,820 output tokens. The [archive](data/runs/) retains
718 queue snapshots including handoffs. Separate replay and checking
of drafts cost 565.5 summed command seconds, native builds 364.9 s
and final source rechecks 134.4 s. Common costs include 302.3 agent
seconds for calibration and 8.0 s building seven native controls.
These figures exclude tool setup, initial contract caches and some
diagnostics. Human time, evaluator authoring, service latency and
individual proof discovery were not independently metered. Polling
can miss brief drafts. Session isolation was procedural. Stage waves,
service load, cache use and only four blocks limit causal attribution.

### Native objective

All **128 first successes and 128 handoffs** met the runtime
objective. Both gate curves coincide. The [raw observations](data/times.json.gz)
cover 251 binaries including 32 inherited controls, in 2,008 pairs
with their matching verified controls. All checksums agreed with
the independent Python oracle. We used the pinned Lean compiler
and `leanc -O3` on the [recorded host](data/host.txt), CPU 4. CPU
12 recorded three busy ticks out of 7,039 total ticks across pairs.
Each binary ran one warm-up and seven measured paired repetitions
in shuffled order with the same seed as its control each round.
Each class includes generating and consuming 128 traces of 512
requests. The Lean theorems establish source behaviour. The native
results also rely on the compiler, runtime, harness and finite tests.

Each entry below is the median over 16 final files of their median
paired time ratios to the corresponding control. The last column is
the largest class ratio among those files. The limit was 2.0.

| Delivery | Powers | Edges | Sparse | Bursts | Worst |
|---|---:|---:|---:|---:|---:|
| Flat | .703 | .714 | .705 | .717 | .783 |
| Blocked | .719 | .705 | .690 | .712 | .778 |
| Masked | .722 | .721 | .730 | .752 | .826 |
| Overwrite | .706 | .715 | .726 | .714 | .755 |
| Merge | .715 | .693 | .699 | .712 | .790 |
| Port | .706 | .708 | .727 | .711 | .777 |
| Direct combined | .713 | .700 | .698 | .716 | .777 |
| Grouped | .579 | .557 | .521 | .537 | .650 |

The objective was loose. Even the worst draft ratio was 0.854.
The generic control passes read, write and indexing functions
through its recursive worker. The emitted flat control C retains
`lean_apply_1/2/3` calls there. Agents typically used specialised
workers with reply accumulators. These differences limit the
comparison. The ratios do not rank the workflows or show that
masking beats a flat implementation.

In 2A the simple grouped expansion scored 0.690–0.723 and the final
worker 0.524–0.588. Both passed. As a separate [placement check](placement.py)
we relinked the generated C with retained padding in 16-byte steps,
verified four distinct worker offsets modulo 64 with unchanged
worker sizes and repeated the pairs. Across placements and classes
the ranges were 0.701–0.740 and 0.534–0.598 respectively. The flat
1A worker scored 0.664–0.741. Placement changed timings but preserved
these comparisons. We did not isolate a single cause.

Across controls and handoffs, linked text including the runtime
ranged from 5,060,608 to 5,071,260 bytes. A [separate probe](data/allocation.csv)
observed 1,024 backing array creations per blocked run and 512
per flat or masked run. None of the instrumented writes encountered
a shared backing array. This covers seed 7822 and the generated
array sites only. List allocation and other copying remain possible.

## 21.7 — What to test next

**Retain the verified releases and the small lemmas that project
onto independent changes.** This queue showed strong local reuse.
The list reference survived storage changes, the capacity proof
survived operation changes and all workflows benefited from having
both branches available. The grouped extension was the cleanest
example of composing an old theorem with a new argument.

**The assigned derivation workflow did not recover its construction
cost in six deliveries.** B and C both tended to prove one concrete
simulation. Even A discovered reusable invariants. None of these
comparisons measures the payback of deliberately building the
evaluator's generic store interface. The experiment paid for what
the agents actually chose to construct. A ceiling on runtime that
every draft cleared makes this chiefly a comparison of development
effort at adequate performance.

The next comparison worth making is advance knowledge of reuse
on the same queue. Tell one group only that several implementations
will be needed. Withhold the specific changes from both groups.
Measure whether a generic interface actually appears, what it costs
to verify and how often a new store can be supplied without editing
the queue induction. If it rarely appears, price a deliberately
commissioned interface in a distinct arm. Match its executable
worker to a specialised control and meter interface construction
separately. Defer another data structure until that comparison can
distinguish interface design from access to a reference.
