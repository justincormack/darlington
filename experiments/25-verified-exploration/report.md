# Experiment 25 — When does dense verification earn its cost?

**A reusable proof made breadth cheap. The larger verified portfolio did not win the delivery test.** On segmented scan the family checked 200 Lean definitions, including all 36 reserved interactions. They produced 100 distinct linked computations. Four choices per campaign sufficed to match every decision of the eager workflow. Unrestricted agents found better implementations on several requests.

The practical recommendation is to explore different strategies early, keep a compact portfolio, and automate its recurring proofs. Leave room to change the implementation itself. Batch verification when the definitions and evidence are already available. This experiment gives little reason to populate a large catalogue in advance solely to improve delivery.

See the [plan](../../experiment-25-verified-exploration.md), [registration](protocol.md), [pilot](pilot.md), [reproduction instructions](reproduce.md) and [worker manifest](data/manifest.csv).

![Cumulative competitive deliveries and reserve performance by search order](delivery.svg)

## Delivering seven changes

The task returns inclusive UInt64 prefix sums, restarting before a flagged word. Inputs have equal lengths by construction. We tested three independent campaigns per agent workflow. Each had a verified starter, the same contract, seven sequential objectives and a 300-second allowance before extension. The dense workflows share an ordered measurement stream within each block. Their selection policy takes the fastest eligible verified choice on training. The unrestricted workflow can invent and test any ordinary Lean implementation. The current portfolio remains available even when a session finishes early.

For each request the reference is the fastest eligible of the starter, calibration agent and 17 second-pilot choices, using the canonical representative of equivalent linked workers. A competitive result passes the theorem check, native oracle and applicable resource test, and takes at most 1.05 times reference time on reserve. Scores use geometric means of median paired time ratios to the local starter. The calibration comparator is compiled separately. See [every nomination and score](data/delivery.csv).

| Workflow | Competitive deliveries by block | Distinct nominees by block | Recurring seconds by block |
| --- | --- | --- | --- |
| A · unrestricted | 6, 7, 7 | 5, 6, 7 | 297.7, 300.6, 299.4 |
| B · dense with individual proofs | 4, 4, 4 | 4, 4, 4 | 279.4, 283.1, 273.4 |
| C · eager family | 4, 4, 4 | 4, 4, 4 | 12.5, 12.4, 12.5 |
| D · on-demand family | 4, 4, 4 | 4, 4, 4 | 14.3, 14.3, 14.3 |

These are three campaigns, with dependent requests. C and D are deterministic policies on three streams. They needed no live proof agent during the fixed phase. B's three fresh agents knew the definitions and current training leaders. They received neither family proofs nor matched-study solutions. They all independently generalised their proofs, reaching 12, 19 and 20 checked canonical workers by the end. All three dense policies selected the same worker at every deadline. The agents in A tried 28, 39 and 35 submissions. We rebuilt 51 distinct successful sources across those sessions, with 17, 17 and 12 distinct graphs respectively within the sessions.

| Request | A median time / reference | B, C and D median | Dense decision |
| --- | ---: | ---: | --- |
| Large throughput | 0.971 | 1.000 | Mask and always write |
| Short latency | 0.966 | 1.020 | Branch and skip resets |
| Rare resets | 0.975 | 1.071 | Skip resets |
| Frequent and clustered | 1.041 | 1.178 | Skip resets |
| Backing storage at most n | 0.901 | 0.995 | Fresh full reservation, widths 7, 9, 10 |
| Reachable code at most 2,970 bytes | 0.887 | 1.000 | Mask and skip |
| Mostly retained inputs | 1.019 | 1.096 | Branch and skip |

All final nominations were feasible. Every miss was slow. The starter alone qualified zero times. A beat the reference by over 5% six times. The first such delivery was request 5 in blocks 1 and 3 and request 1 in block 2. No dense choice did. The first decision alone hides the difference. At 70 seconds A qualified in zero blocks, B in two and C and D in three. At 140 seconds all qualified in all three.

The shared family was strong on the large random case. A used several different solutions for the later decisions, including direct word-indexed loops with separate reset handling and a fresh output loop under the storage constraint. The same algorithm expressed through a common parameterised loop could cost more. The largest gaps merit investigation even where the mathematical computation is identical.

## Costs and what was actually shared

[Accounts](data/accounts.csv) separate agent session wall time, shared generation and build, training replay and proof work. They are sums of measured work, separate from the clock used for deadlines. They include waiting for the next request in a running agent session. C and D can stop between requests. The totals exclude study-only evaluation, timing the reference, packet delivery, graph analysis and reporting. They are not CPU seconds or estimates of human effort.

The agent clocks ran live. The evaluation harness reconstructed the fastest standing portfolio from timestamped attempts, replaying training for A's verified sources and checking B's submitted proofs externally. Results scored by this rule were unavailable to participants. We charged B 30 seconds at launch for generation and shared work and required the individual external check to fit when deciding readiness. For A, replaying all training even on requests predating a source adds 1.6–2.3 seconds to the session account. In block 2 this puts that conservative total 0.6 seconds over the allowance. The last chosen source had been ready by 68 seconds. Late replay did not qualify late work. Trials with failed proofs remain in the archives. There is no complete performance ranking for unproved code.

A fresh common build excluding Family cost 8.06 seconds, shared training about 2.8 per block. B's additional external rechecks cost 12.5–16.9 seconds. C checked 100 canonical bindings in one batch, about 1.00 second plus 0.60–0.64 to build the library. D checked four separately over seven requests, about 2.84 seconds plus the same library. C and D crossed in recurring checking cost at the second distinct request. A single binding was cheaper than the eager batch. Process and import overhead matter here.

**Cold start changes the answer.** From first design, we recorded 143 elapsed seconds for the common packet and starter, 69 for the generator, 71 for proof infrastructure, 56 for pilot measurements and diagnosis and 39 jointly for adapting the calibration algorithm and proof. The calibration session took 175.9 seconds concurrently. These are investigator windows with waits and overlapping tasks. They include discarded work. We cannot allocate active authoring time, investigator tokens or host CPU precisely.

- With calibration treated as inherited and the joint adaptation charged once, B costs 381–391 seconds, C about 191 and D about 193 across seven decisions. The agents' elapsed time includes waiting. This accounting favours automated policies.
- Starting after common packet preparation and charging the whole 235-second concurrent pilot path once places B at 508–518 seconds, C at about 247 and D at 249. Those last two can finish inside 300 seconds, yet miss early deadlines.
- [Replaying the readiness cutoffs](data/budgets.csv) with the authoring windows debited gives B four competitive deliveries across blocks and C and D six each. Charging the whole pilot before release of dense work gives zero competitive deliveries for each dense arm. The first newly available choices arrive after the last objective on which those choices would qualify. A still has the ordinary starter and its own search. These are accounting sensitivities with fixed search histories, not independent cold sessions.

We observed a large saving in recurring certification. The data do not establish all-in payback. In particular, B was given a live proof session for the whole sequence and did more than the minimum four proofs. Its elapsed time is a poor estimate of the least possible cost of selective proof. [Session records](data/effort.csv) retain elapsed and available token counts separately. CPU totals, several interrupted extension token counts, historical tool costs and a common conversion between inference and host cost are missing.

## Proof composition and matched work

[Spec](Spec.lean) gives a recursive mathematical list result. [Start](Start.lean) proves the reference array traversal. [Engine](Engine.lean) separates the reset expression, fresh reservation or reuse, grouped iteration and a direct word-sized loop. [Family](Family.lean) proves that the unprocessed suffix is unchanged and that the processed prefix followed by the remaining scan has the specified result. A width lemma combines steps and a quotient/remainder identity accounts for partial groups. The direct proof uses a separate induction. Both fall back to the starter if the size cannot be represented. The theorem covers wrapped arithmetic and empty arrays. Caller lifetime, allocation, emitted C and the compiler are outside the theorem.

All 151 development bindings passed. After freezing the library the first attempt succeeded for every held-out case.

| Reserved group | Passed | Batch proof and external check | Recorded dependency edges |
| --- | ---: | ---: | ---: |
| Mask with in-place storage, including direct paths | 14/14 | 0.729 s | 926 |
| Grouped post-add reset with reduced reservation | 22/22 | 0.761 s | 711 |
| Width seven controls outside those interactions | 13/13 | 0.760 s | 600 |

The checks used existing width and operation lemmas. No new side conditions, repairs or invalidated proofs. Zero width is excluded by the generator. These are new combinations of known axes in a deliberately compositional design. They give no estimate of success on a new algorithm. Named bindings still require checking. A separate clean replay rejected an admitted wrong worker, a new axiom and a valid theorem for a different worker.

For the [36-worker matched cohort](individual.py) we compared a shuffled stream with nested training-based shortlists. Each individual route had one fresh session with 260 seconds and the option to reuse its own work. Entries give the first successful recorded source later confirmed externally. Family entries are independent cumulative-size batch checks using an already constructed library.

| Verified workers | I shuffled | T best first | F on I order | L on T order |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 56.1 s | 42.5 s | 0.73 s | 0.73 s |
| 5 | 75.9 | 87.8 | 0.71 | 0.74 |
| 10 | 88.8 | 109.0 | 0.73 | 0.74 |
| 20 | 117.4 | 115.3 | 0.78 | 0.78 |
| 36 | 127.6 | 148.8 | 0.82 | 0.80 |

The family check for all 200 took 1.27 seconds. The proof authoring window alone exceeded either agent's first result. Both agents derived general iteration, suffix or prefix and operation lemmas. The T session saw the complete ordered shortlist, so this measures order and reuse. The delivery campaign tests genuine delayed requests. The matched comparison has one session per order, no repeatable all-in crossover and no evidence for a 50-worker individual cost.

## What breadth bought

The [pilot](pilot.md) failed until an unrestricted agent introduced a faster traversal. We retained that dependency. In the second pilot a 17-worker batch was usable at 3.42 seconds versus 2.96–3.01 for the first standalone worker and 50.68 serially for all 17. A proof-only rerun cost 0.75 seconds for the batch. A batch delays the first result slightly but amortises setup and imports.

The six diversity counts were **200 legal tuples, 200 different definition expressions, 100 linked graphs, 12 strategy groups, 24 confirmed competitive workers and two individually indispensable workers**. The last two counts refer to competition inside U. The [graph comparison](fingerprint.py) traverses the exported call and local helpers to the common runtime ABI. It retains sizes, constants and branch structure. Renamed and unused code controls agree, a changed constant separates. A first attempt included constant names and failed that control. No unresolved indirect calls in U. Fingerprints are empirical. Pre/post and mask/scale frequently collapse. Interchangeable groups matter as well. For example 19 full-reservation workers qualify inside U on request 5.

[Policy replay](data/curves.csv) gave geometric mean reserve time relative to the fastest eligible member of U at each budget.

| Order | 5 | 10 | 20 | 50 | 100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Systematic | 1.395 | 1.381 | 1.383 | 1.264 | 1.003 |
| Random | 1.237 | 1.196 | 1.105 | 1.052 | 1.003 |
| Local greedy | 1.236 | 1.207 | 1.120 | 1.089 | 1.003 |
| Stratified | 1.236 | 1.023 | 1.005 | 1.003 | 1.003 |

Direct workers come last in index order. Much of the difference is early access to these choices. A small mean gap within U does not guarantee meeting an external reference on every request. [Matching the number of distinct tested A sources](data/equal.csv) gives 20 competitive A deliveries, seven for stratified replay and three for systematic. Matching checked graph counts gives six and three. This replay grants the dense policies verified access and measures search order alone.

## Why the same decision lowered differently

The same skip rule helped when resets were frequent. A routine that accepts a Boolean policy still paid a test. The following [reproducible extracts](reproduce.md#inspecting-lowering) are from the 200-worker build. The IR passes the successful size comparison as the true value of the skip flag.

```text
let x_5 : u8 := Nat.decLt x_3 x_4
...
Bool.true →
  ...
  let x_10 : obj := go._at_.wpostwrite1.spec_0._redArg x_5 x_2 x_7 x_1 x_8 x_9
```

```c
// Solution.c, shared post-add loop, line 60882
if (v_skip_24249_ == 0)
```

```asm
1d9e85: cmp BYTE PTR [rsp+0x4],0x0
```

We investigated after freezing delivery. [Explicit specialisation](specialize.py) on the operation and skip argument moved the size comparison into the recursive loop. Generated C now executes lean_obj_once followed by lean_nat_dec_lt in that loop. An extra non-inlined entry required one proof unfolding and still retained the comparison. [A literal skip loop](literal.py) removed the policy parameter and used a short recursive equality proof to reuse the original invariant. Two termination attempts failed until the proof supplied the natural-number index inequality. All three revised builds checked all 200 bindings.

| Post-add skip implementation | Linked bytes including fallback | Range of median time ratios to frozen worker across seven workloads |
| --- | ---: | ---: |
| Original | 3,002 | 1.00 |
| Explicit specialisation | 3,196 | 1.21–1.43 |
| Extra entry boundary | 3,237 | 1.15–1.27 |
| Literal loop | 2,980 | 0.94–1.00 |

See [all paired results](data/lowering.csv). Ratios include workload-only diagnostics where the worker would violate a delivery limit. The literal mask/skip worker shrank from 2,936 to 2,846 bytes. Gains were smaller than the largest observed gap to A. The flag alone does not explain the whole difference. This is evidence for checking specialisation of the emitted worker even with a reusable semantic proof.

## Robustness, extension and transfer

**Measurement.** We used the Ryzen 7 255 host and pinned Lean 4.37.1. The C driver consumes the submitted references inside the timed wrapper and independently checks every output word and any retained snapshot after timing. Training used three warm rounds after warmup, confirmation and reserve five, with shuffled calls. Graph-identical definitions were measured separately in confirmation. Reserve uses canonical representatives. Seeds, order and sibling ticks are in the raw files. The short case includes reading the clock. The [separate paired comparison](data/paired.csv) reran all frozen nominees against the eligible references with absolute time, rotating binary order in five blocks. A qualified 21 times and the dense choices 11. Several calls near 5% are sensitive to the local baseline. Keep the registered 20 and 12.

The linker discarded the original pilot padding. Those comparisons establish fresh-seed behaviour only. A corrected retained symbol produced four distinct placements at 16-byte intervals for the exported entry. All twelve inspected graphs matched across placements. Post/skip took 1.12–1.15 times mask/write on large random data and 0.86–0.88 times it on frequent and clustered resets. On a separate 1,048,577-word case mask/write took 0.52 times starter on consumed random data but 0.96 on retained low-reset data, where a fresh full output took 0.85. Cold process calls are archived separately. Shared host load, independent linking and source-dependent instruction placement remain limitations.

**Extension.** Twelve new 75-second sessions inherited their own workflow's last choice. Seven changed it on training. B3, C1, C3, D1 and D3 improved reserve time by over 5%, all moving from slow to competitive. A1 improved slightly and A3 regressed slightly. Both remained competitive. The best changes included spelling out the skip loop, using a different traversal and selecting fresh output based on observed flags. The extra time let some agents escape the parameterisation. A, B, C and D finished request 7 with 3, 1, 2 and 2 competitive deliveries respectively. Nine sessions hit the time limit. Only completed verified trials counted. B had to link more definitions per attempt. Extensions used short trial measurements compared with standing training results, so small differences are particularly uncertain.

**Transfer to capped encoding.** We adapted Experiment 24's checked 3C run encoder, attempt index 4, into two loop choices times four reservation policies. The generator, binding checker and measurement schedule transferred. The recurrence proof came from the encoder. The scan invariant and driver did not transfer. A separate C oracle checked ordered chunk lengths and retained inputs. Eight definitions built, checked and ran in 2.68 seconds of recorded commands. Historical authoring costs are unavailable. On ordinary callers the fastest eligible training choice specialised limit one and used bounded reservation. It took 0.878 times the fixed 32-slot general worker on reserve. On changing caller capacity to 3n+33 it exceeded the 3r+32 return limit on both limit-one classes. The general bounded worker met the limit and took 0.960 times baseline. Full or optimistic prefix-based reservation failed on inputs starting with nine distinct words and ending in a long run. The capacity observations are sampled.

**History.** One fresh agent with the compact portfolio and one with the full history both chose post/skip for the new all-reset retained workload. It took 0.273 and 0.274 times starter on two hidden seeds. Both correctly identified an unnecessarily detaching alternative and suggested scanning flags until the first needed update. That extension remains unevaluated. The sessions took 24.6 and 22.5 seconds and used 9,352 and 13,774 uncached input tokens respectively. One pair cannot establish a history benefit.

**Pruning.** The [probe replay](data/storage.csv) confirmed that all storage nominees used exactly n slots on their own training, confirmation and reserve inputs. The backing-slot probe found a retained 4n-capacity input detached into 32,772 slots at n = 8,193, while fresh full reservation used 8,193. The [held-out check](prune.py) used 12,289 words. Restricting search to full reservation admitted all 24 feasible canonical workers at 4x capacity and cut the probe from 24 to 9 ms. Timing feasible workers still cost 132 ms. With exact input capacity the same filter excluded 28 more feasible workers. The best time worsened by about 1.2% in the independent sweep. Ranking full reservation first retained coverage. Treat caller capacity as an explicit condition for pruning. Slot counts exclude boxes, headers and allocator overhead. The probe and oracle do not prove native resource bounds.

## Decision

Retain the small composition lemmas, the failed specialisation examples, caller conditions and an executable check of the chosen worker. Use selective proof for a single new choice. If the proof library already exists and several distinct choices are likely, this Lean setup rewarded checking them together. Keep an unrestricted phase for algorithm and representation changes. For the next experiment, compare the same small stratified portfolio with and without an unrestricted extension under equal active budgets. Measure proof preparation in separate, timed sessions and give all methods the same ability to batch checks. That would distinguish the benefit of proof reuse from the benefit of spending less time in compiler startup or waiting for requests.
