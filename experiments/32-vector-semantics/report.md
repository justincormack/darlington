# Experiment 32 — How far do checked vector rules travel?

[Plan](../../experiment-32-vector-semantics.md) · [Registration](registration.md) · [Implementations and timings](corpus/README.md) · [Evidence and replay](replay.md)

**The checked lane rules solved both public Rust failures from Experiment 31. They established no complete group on the seven fresh implementations.** All seven authors independently deferred part of the count in bit planes. The new state representation changed what it meant to have counted a prefix. Recovering register names or adding one missing opcode would have been insufficient.

At the same local scope, direct authors and authors building interpreters recovered two new pair loops and both scans, subject to the review qualifications below. One interpreter author missed a release, and one direct author missed the second scan. The strongest common automatic check still stopped at the two public loops. There was no observed payback for the additional Lean construction. This experiment does not establish that direct arguments give the same assurance as checked lane equations.

The most promising next investment is a small set of **ways of decoding the accumulated result** plus a precise description of where each loop starts, what has already been consumed and how it exits. The same arithmetic argument applied across rather different schedules once we supplied that information. Another blind test would be needed to measure its value.

## What ran

We reserved [separate families for 32 and 33](reserve.md), published the [group relation](Group.lean) and [header obligations](contract.md), reproduced 116 prior receipts and their trace audit, and reran the Experiment 30 role audit. The two known adjacency workers R1 and R3 were public. Seven independent source authors received the interfaces and language assignments without a suggested popcount algorithm. Their sources froze before lowering. The evaluator built both placements, designated the cuts and held back the [state maps](corpus/premises.md). No Experiment 33 cases were commissioned.

Three blocks of three ephemeral authors received the same linked listings in [six releases](data/stages.json). Authors in I wrote direct arguments, those in R built reusable Python interpreters and those in V proposed register maps, instruction traces and reduction edges. Only each author's own preceding files carried forward. All could state extra premises. There was no feedback from other arms. We used the final saved files at the deadline, including files saved before a launcher kill. Seven of 54 sessions hit the cap. One, interpreter author 3 on P1/P2, left no answers. The protocol isolates information by instructions and packet directories, without proving isolation. The host, CLI and inference service were shared.

Two different mechanisms evaluated V. [Symbolic replay](verify.py) checked the proposed steps against actual operands and checked the conditional group using Python and Z3. [Lean replay](kernel/README.md) used a separate producer to derive and check the physical vector equations for the same binary. The author did **not** supply the Lean proof. [Agreement checks](audit.py) bind the public accumulator destinations, carry, constants, code region and inputs. These mechanisms do not compose into a Lean group theorem. I and R received the same symbolic cross-check without V's trace requirement. One independent reviewer per case saw the arguments with names shuffled and traces removed. Style could reveal the method. [Static interpreter review](interpreters.md) checked reuse and the remaining argument separately.

### Local groups

Numbers count submissions out of three per method. The first three columns are reviewer acceptances of arguments under the supplied packet, including manual arguments from V. The final column counts successful machine replays across all nine submissions, requiring both placements. A zero can mean unsupported. [Decisions](data/jobs.csv) · [Masked reviews](data/review/) · [Cumulative route scores](data/curves.csv)

| Worker | I | R | V argument | Replayed | Main difference or blocker |
|---|---:|---:|---:|---:|---|
| R1 Rust, 16 pairs | 3 | 3 | 3 | 9 | Blend, permute, carry, four sums |
| R3 Rust, 32 pairs | 3 | 3 | 3 | 9 | Transpose, two sums, different cursor and flag producer |
| P1 ordinary Rust, 128 | 0 | 0 | 0 | 0 | Two sets of planes, spills and horizontal reduction |
| P2 assembly, 64 | 2 | 2 | 1 | 0 | Aligned steady step, peeled entry, biased lookups. Packet covers only one phase |
| P3 intrinsics, 32 | 0 | 0 | 0 | 0 | Rotated group, padded first block, incompatible phase in packet |
| P4 assembly, 64 | 3 | 3 | 1 | 0 | Reloaded boundary, four planes, zero-extending ESI update |
| P5 LLVM IR, 64 | 3 | 3 | 1 | 0 | Indexed cursor, ordinary table, qword shift, two rounded limits |
| Q1 Rust intrinsics, 64 words | 3 | 3 | 1 | 0 | Interior words, opposing tables, outer query state |
| Q2 assembly, 64 words | 2 | 3 | 1 | 0 | Two peeled strips, seeded middle count and byte counter one group ahead |

For the route score we require a reviewed argument covering the actual steady phases, actual interpretation for R and both automatic checks for V. I delivered 6, 5 and 6 of nine groups, R delivered 6, 6 and 6, V delivered 2, 2 and 2. Counting only workers that all three authors in a route recovered leaves 5, 6 and 2. Only R1 and R3 passed all three policies. There is no credit for the extra V prose as checked evidence. All review results concern code at placement 0 with [identical group operands checked at 32](audit.py), allowing RIP displacement changes to the same data.

**Two defects in the packet limited this comparison.** The [author task](task.md) required i divisible by k and no stores. The intended interface allowed an implementation-specific progression and private scratch. P1 really writes two spill slots. P2 enters the steady header at 63+d pairs after alignment, with d in 0…3. Divisibility restricts it to d=1. P3 enters at 31 modulo 32, so the packet's synthetic phase cannot justify the cleanup cursor. Several authors correctly identified the actual P3 phase, including interpreter author 2. The masked reviewer declined the incompatible handoff. We left these results open instead of retroactively relaxing the test. They are poor evidence about the intrinsic difficulty of proving those implementations. The backward-edge [locator](data/locations.csv) included eight of nine designated regions, often among several candidates. It missed P3's jump from +391 back to +96 inside a step from +376 through +374.

Other misses concern real evidence quality. A P2 argument named the wrong overwritten register. One P3 expression gave a counter that would continue at exhaustion. A Q2 submission omitted all four live planes from its accumulator map. Q2's incoming value includes both peeled strips, even though its cursor has visited only part of the middle. We credit its conditional increment for an arbitrary fixed seed. Establishing the seed is a function obligation.

## Which rules transferred?

For the two public loops the first lane needs the previous block's final word. R1 [permutes qwords](https://www.felixcloutier.com/x86/vpermq) after a blend. R3 transposes the words. Both compute adjacent XOR, take low and high nibbles, [shuffle within each half](https://www.felixcloutier.com/x86/pshufb), add counts bounded by eight and [sum eight byte differences](https://www.felixcloutier.com/x86/psadbw) against zero. The [audited lane equations](audit.md) account for every input and old accumulator once. Scalar progression, nonwrapping addresses, flags and cleanup roles still require the map and review. In R3 the second ADD sets the branch flags.

The frozen kernel stopped at a non-register operand on P1/P4/P5, an aligned load on P2/Q2, the cut on P3 and OR on Q1. The additional O1 variants also missed, including scalar P1v and byte-identical P5v. On the rebuilt public scan it rejected an earlier scalar move. A [narrow diagnostic change](extension.py) admitted MOV RAX,R14 before a load through RDI and R14. The first attempt still failed because an unused scan parameter produced a Lean warning. Renaming it yielded the four-word scan equations at both placements. Public pair equations replayed again. Neither fresh scan became supported. The underlying nibble proof was unchanged.

### A different useful unit of reuse

[After seeing the pair cases](planes.py) we tested a single bit position of a carry-save counter. Four incoming low digits and sixteen new bits give 1,048,576 possible assignments. A Python integer represents the truth table of each wire. Replaying the actual AND, XOR and OR gates and comparing all five output digits with independent binary addition avoids enumerating entire vectors. The largest column total is 31. Since the gates are bitwise, summing the identities gives this decoded accumulator, modulo 2⁶⁴.

    scalar + 16 × sum(high qwords) + Σⱼ₌₀…₃ 2ʲ × popcount(plane j)

The two lookup tables contain 4+count and 4−count. Their absolute difference adds the nibble counts. The [independent review](audit-extra.md) checked the actual loads, tables, continuity, flags and exits on P2 and P4 at both placements. This recovered the general steady step including P2's other phases. It took about 37 elapsed seconds to develop the diagnostic and about 10 ms per link to run. The follow-up review including controls took 146 s. These are trusted, reviewed results.

The pair diagnostic was frozen at 6b91a9c before running it on the scans. The scan maps had already been seen. Q2 passed its gate and lookup checks. Q1 passed the gate arithmetic then failed because a shuffle moved ahead of an independent mask and the final addition exchanged operands. [Residual sequences](data/scan-planes.jsonl) leave scan control to review. The post-release diagnostic is deliberately narrow. It does not model arbitrary register aliases or certify unseen encodings.

We did not obtain successive unseen confirmations for four separate repairs. The staged authors adapted independently, and the common checkers remained frozen. By the time we developed the counter diagnostic the other pair cases or their premises were exposed. We count **zero** blind extension wins. The joint convergence on bit planes also limits algorithm diversity. The public versus new comparison changes arithmetic and control together.

## Independent controls and scope

The [24 held-out mutations](faults/README.md) all descend from R1. The trusted group pass admitted 11 of 12 locally valid cases and zero of 12 invalid ones. F16 was a valid alternative shift outside the model. Six valid groups had invalid entry, cleanup or ABI behavior. F12 went the other way. A dword add is safe for the bounded reachable values but fails on arbitrary qword accumulators. Debugger witnesses and guarded calls exercise the distinction.

Lean admitted ten projected expressions including F10 and F20 with bad scalar control. That is correct at expression scope. Incorrect preheader data can prevent projection even when a conditional group is valid. All seven [certificate challenges](kernel/public.jsonl) were refused, including omitted instructions, a stale model, different worker or claim and reversed lane equations. The last took 18.31 s to fail, exceeding the registered 15 s budget. The kernel launcher actually used 60 s per Lean process. Count that refusal as a timeout at 15 s. All timed successes were within budget. Twenty further [binding checks](audit.py) rejected missing steps, edges, scalar roles, accumulator terms and wrong carry.

The review found a reuse hazard in the trusted checker. All qwords of the lookup table share one tag. Permuting them could change the data invisibly. The offline audit restricts the successful groups to direct table consumption as a shuffle source. Neither moves the table. **Do not reuse the tag model without that restriction or an explicit qword identity.** The actual Lean trace checks concrete table equations. Trust still includes the decoder, ELF mapping, instruction definitions, Python extraction and rendering, Lean including native certificate evaluation, the unchecked Z3 answers and the mapping into [Group32](Group.lean). No proof here establishes the decoder, the processor or the full combined checker.

## Cost and the value of the rule

Elapsed session seconds include launching, model latency, tool use and failed work. These are proxies for effort. Each of the nine authors received the same 750 s allowance, split 240/120/90/90/90/120. V had **additional** preparation outside that allowance. Equal cold comparisons below debit that work before admitting its checkpoints. We have no separately metered human minutes, active inference time or monetary cost.

| Through release | I median cumulative s | R | V with tools | V cold | Shared review s | New supported groups common to I and R |
|---|---:|---:|---:|---:|---:|---|
| Public | 102 | 147 | 102 | 556 | 218 | R1, R3 |
| P1/P2 | 212 | 267 | 215 | 669 | 454 | None across phases |
| P3 | 302 | 357 | 296 | 750 | 603 | None |
| P4 | 370 | 425 | 362 | 816 | 722 | P4 |
| P5 | 460 | 504 | 425 | 879 | 854 | P5 |
| Q1/Q2 | 573 | 613 | 526 | 980 | 1,140 | Q1 |

For a single route portfolio the cold column charges the [454 s Lean implementation and documentation](kernel/README.md) once. The same model served all three V authors in the actual study. Its executable freeze took 395 s, longer than any single author's initial allowance. The common symbolic evaluator and packet checks were external to **all** arms. Their creation and pilot overlapped the coordinator interval from registration at 16:54:24 to 16:57:45, including about 98 s on the scalar and vector pass. No isolated common setup time is available. V would also need this pass to deliver the combined result. The cold columns compare incremental route costs given that common infrastructure. Treat the total cost of recreating the inherited infrastructure as unknown.

* **At equal author budgets** of 240, 450, 600 and 750 s, median cumulative counts at completed release checkpoints, charging V construction, were I 2/3/6/6, R 2/3/4/6 and V 0/0/2/2. Review was applied retrospectively. At the only exact three-way match, the two public groups, the first reviewed portfolio required an additional 218 s of shared review. In real elapsed time the masked verdicts arrived 420 s (R1) and 447 s (R3) after the first author launch for all routes together. There is no observed crossover at equal coverage. Finishing a faster unsuccessful submission cannot establish lower cost per result.
* **Application and checking.** Across 54 author sessions the elapsed sum was 5,067 s, with about 762 s from first launch to last exit. [Session records](data/jobs.csv) retain available token counts, including cached input. Six of the seven killed sessions lack usage records. Individual author trajectories used 0.045–0.128 s of common replay for the groups they submitted. The shared Lean run used 7.18 s across the four public links and 0.97 s on 14 early refusals. The low latter cost measures stopping. [Raw histories](data/curves.csv) show the separate cumulative clocks.
* **Independent review.** [Nine masked reviews](data/reviews.csv) took 1,140 summed seconds including 150 s for Q1, where a complete verdict was saved before timeout. Charge them once across all arms. They were joint reviews, so no per-arm savings can be derived. The [public audit](audit.md) took 200 s, [interpreter audit](interpreters.md) 225 s, and [controls and diagnostic audit](audit-extra.md) 146 s. These are separate from the case reviews. Only the dedicated audits recorded an obligation breakdown. We did not exercise a workflow that skipped review of already checked facts.
* **Implementation and evaluation.** [Seven fresh sources](corpus/data/authors.csv) took 930 summed seconds, 180 s on the critical path. Building 15 keys took 0.71 s. Native tests and timings used about 21.3 s across two launches per task. [Corpus accounting](corpus/README.md) separates CPU, peak memory, evaluator work and traces. None of these implementation costs varies by proof route. Additional mutation design, harness development, coordination and reporting have no reliable isolated charge.

### Same unfamiliar loop with and without the result

Four fresh direct authors saw the same new three-copy linked fragment with an advancing pointer and a remaining count rounded to 12. Two received the checked vector conclusion for those instructions. The other two derived it. All four gave the same cursor equation and passed [independent replay](data/contrast-checks.json). With the rule they took 45.66 and 53.29 s, without it 43.65 and 49.90 s. Proof text shrank by 78 and 68 characters respectively. That small contrast gives no evidence of an author-time saving. They still had to establish all loads, progress and the exact remainder on exit. These are conditional fragments without a valid entry for arbitrary calls.

### Scaling one idiom

[Three fresh processes per width](data/lean-scale.json.gz), shuffled. The actual vector instruction count doubled each time. Medians include a fresh model build in total wall time. Generation excludes decoding and rendering. RSS is the maximum child high-water mark in KiB.

| Copies | Ops | Certificate bytes | Generation ms | Lean replay s | Total s | Peak KiB |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 13 | 2,289 | 0.18 | 0.257 | 0.98 | 639,464 |
| 2 | 26 | 3,786 | 0.23 | 0.359 | 1.16 | 643,140 |
| 4 | 52 | 6,818 | 0.33 | 0.597 | 1.33 | 643,240 |
| 8 | 104 | 12,903 | 0.51 | 1.344 | 2.08 | 642,660 |

Median empty Lean startup was 0.123 s and Python checker help 0.065 s. The model alone took 0.63–0.69 s. Certificate size grew much less than eightfold, and no width timed out. [Full measurements](data/scaling.csv) include proof size and CPU. [Twenty-seven fresh checks](data/rechecks.json) replayed saved certificates without regenerating the proposed derivation.

## Functions, compaction and measured choices

Four [independent whole-function attempts](data/full/) had 120 s each. R1 delivered in 99.66 s. P2 timed out without a proof. Q1 and Q2 timed out with partial files. Q1 labels itself complete but stops before proving the remaining paths including reduction, partial groups and output. Q2 identified that a LEA annotation did not supply the bytes or alignment of the masks it needed. [Another 94 s of independent review](full-audit.md) confirmed R1 and completed Q2 by checking the actual linked bytes, alignment and three corrected carry offsets. Only R1 gets a complete-at-deadline result. Neither result is machine-checked end to end.

### Compaction contrast

After the scan release we rebuilt the [16 historical links](../29-portable-verification/compact/report.md), replayed the two Lean table proofs and 14 controls, and confirmed the 65-instruction assembly adaptation and shift refusal. Two fresh [arguments on packed and strict](data/compact/) used 174.27 and 180.04 seconds within a separate 180 s allowance each. The interpreter author hit the cutoff after saving code and argument. We cross-checked them against the historical decoded blocks and protected suffix records. These are supplementary arguments on public links, outside the masked portfolio. No new independent end-to-end acceptance is claimed.

At each of four quartets the sign mask of the low bits shifted by 63 chooses eight bytes at table base plus eight times the mask. The bases at placement 0 are 0x403004 and 0x4030a0. Byte widening feeds the two dword indices per retained qword in order. Selected words contribute to a modular sum and POPCNT advances the cursor. The loop advances 16 input words and repeats below the rounded end. Reduction combines the halves. The scalar path handles the length modulo four then complete quartets, testing each low bit before storing. Both variants preserve the committed prefix with full capacity. Packed writes four words at a time even at zero mask, which is legal within n slots but can overwrite the uncommitted suffix. Strict masks by count. The archived suffix probes faulted on packed and passed on strict at both placements. A bad scalar tail passed the historical vector check. The counting kernel provided no certificate for these permutations or stores. Reuse came from the earlier table theorem and data-flow checker, including [E1's prior 35.8 s cold proof work](../29-portable-verification/proofs/data/audit/matched.csv) and the earlier integration effort.

### Cost of excluding implementations

[Selection by stage and class](data/selection.csv) uses each worker's slower same-placement ratio to the scalar pair or vector scan baseline and then the maximum over workload classes. Lower is better. The tested pool is fixed for comparison, and each route requires all three repetitions. These are **whole-call measurements filtered retrospectively by local evidence**. Short calls can bypass the group entirely.

| Task | Fastest tested | I | R | V | Complete at deadline |
|---|---|---|---|---|---|
| Pairs | P2 0.571 | P4 0.590 | P4 0.590 | R1 0.785 | R1 0.785 |
| Scan | Q2 0.738 | Q1 0.909 | Q2 0.738 | None | None |

On repeat, P2/P4/R1 gave 0.572/0.587/0.780. The fastest streaming variant changed between launches. The post-exposure plane argument restores P2 locally. Q2 led each scan class twice, but froze 0.272 s past its 175 s source target and before the hard cutoff. Excluding it gives Q1 the lowest worst ratio among scans, also recovered by I and R. These comparisons do not establish a causal cost for stronger evidence on arbitrary workloads.

## Decision for Experiment 33

Carry forward the frozen [Pop32 model and projection](kernel/) at ba5d224 with its [cost ledger](data/curves.csv), [scalar checks](verify.py) at 48c353d and the table-use guard in [audit.py](audit.py). Treat the later [scan change](extension.py) and [counter experiment](planes.py) as separate diagnostics. Keep the reserved implementations independent. Charge new bindings, any changes and the remaining audits explicitly.

Before asking for a proof, record the physical entry phase, the prefix already covered by padding or peeling, the accumulator decoding, private writes and the consumer's exit equation. Verify that a legal entry exists and that the chosen cut can actually recur. A uniform counter premise made a useful rotated implementation impossible to score here. Test whether exposing those facts at lowering time avoids that failure. The evidence supports trying this small change before investing in a general vector instruction language.
