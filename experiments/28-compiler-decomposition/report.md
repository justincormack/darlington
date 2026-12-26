# Experiment 28 — Decomposing the optimising compiler

[Plan](../../experiment-28-compiler-decomposition.md) · [Replay, workloads and costs](replay.md) · [Backend study](backend/report.md) · [Agent trials](agents/report.md) · [Reproduction](reproduce.md)

**Keep the optimising compiler as the default. Give agents the option to test small pass sequences alongside their source changes.** Explicit Rust SIMD largely displaced automatic vectorisation in the hot loops. It made ordinary inlining, cleanup and the optimising register allocation path much more consequential. A short recipe could work very well on one implementation and fail on its successor. The single recipe selected across the corpus kept 114 of 117 written transformations.

There was also a resource failure. Inlining without subsequent cleanup produced two bitmap workers that returned correct answers but exceeded their 4 KiB stack allowance. The same Rust and backend passed with scalar replacement after inlining. A pass choice can change whether an implementation satisfies its contract.

## Did explicit source substitute for compiler work?

We revisited four implementation histories from Experiments 26 and 27. Each row gives whole-request microseconds on fresh inputs in the original four regimes. **M** is a four-step minimal middle-end, **R** the frozen family choice shared within each comparison, **F** the verified expansion of standalone LLVM O3. All three lower through the same optimising backend. Direct rustc is a separate control. Use the [class results](data/scores.csv) for actual individual workloads. The mix gives all classes equal weight on a log scale.

| Worker and decision | M µs | R µs | F µs | M/F | Compared with | Interaction | Result |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |
| b0 scalar bitmap | 70.72 | 35.84 | 35.84 | 1.97 | | | |
| b1 AVX2 nibble counts | 2571.17 | 30.17 | 30.17 | 84.88 | b0 | 43.03 | Complements |
| b2 vector scan and short-range path | 1281.31 | 26.50 | 26.50 | 48.22 | b0 | 24.42 | Complements |
| b3 final specialised scan | 1268.52 | 26.01 | 26.01 | 48.92 | b0 | 24.83 | Complements |
| bir hand IR scan | 49.23 | 36.13 | 36.13 | 1.36 | b0 | 0.69 | Substitutes |
| c0 conditional compact | 17.13 | 11.45 | 11.45 | 1.49 | | | |
| c1 unconditional stores | 13.63 | 12.03 | 12.17 | 1.13 | c0 | 0.75 | Substitutes |
| c2 vector sum | 217.95 | 8.50 | 8.42 | 25.98 | c1 | 22.82 | Complements |
| c3 grouped vector sums | 214.88 | 7.73 | 7.83 | 27.44 | c1 | 24.28 | Complements |
| cir hand IR compact | 16.90 | 11.44 | 11.44 | 1.48 | c0 | 0.98 | Unresolved |
| h0 standard hash | 2042.04 | 158.34 | 158.72 | 12.60 | | | |
| h1 hasher, reserve and query changes | 576.08 | 30.17 | 30.17 | 18.83 | h0 | 1.49 | Complements |
| g0 two billing banks | 96.95 | 21.60 | 21.60 | 4.48 | | | |
| g1 eager predicate | 97.07 | 19.84 | 19.84 | 4.90 | g0 | 1.08 | Unresolved |
| g2 four banks and grouped traversal | 36.64 | 16.75 | 16.75 | 2.27 | g0 | 0.50 | Substitutes |

The [paired interaction](data/interactions.csv) divides the new M/F by the old M/F within the same seed and placement. Above 1.05 indicates a larger relative gain from the full pipeline, below 1/1.05 a smaller gain. We required agreement of at least four of five seeds at each placement. Six comparisons showed complementarity, three substitution and two remained unresolved. All eleven R/F interactions were inside the band. No M/F mix or class in those pairs showed full hurting beyond the margin across the placement summary. These comparisons share ancestors. Several historical revisions change multiple decisions. They do not estimate the incidence of each outcome in software generally.

**Substitution alone is a poor selection rule.** c1 lost on the mix under full. On unpredictable 50% input it cut time from 34.65 to 12.32 µs, yet on sparse input it increased time from 7.47 to 11.97. g2 both reduced compiler dependence and improved the original mix, with peak measured heap growth rising from 48 to 80 KiB. On rare acceptance the full ranking reversed, 56.56 µs for g0 versus 74.08 for g2, even though the interaction fell further to 0.145. The faster hash h1 remained more dependent on optimisation despite a large absolute improvement under both routes.

The [assembly controls](data/cases.csv) took 48.12 µs for scan and 12.53 for compaction. The unseen prefix index p9 took 1.21 µs on the bitmap mix but 1.05 µs for five queries against b3's 0.59 µs. Construction matters. This is a different algorithm, outside the interaction table.

## Which mechanisms mattered?

We inspected the [actual pass runs](data/builds/), verified and lowered intermediate snapshots, then repeated selected [single occurrence removals](data/follow.csv) with the rest of the pipeline intact. The stage times below use three diagnostic seeds and one placement. They show what happens if optimisation stops there. The last column uses five further seeds at both placements. The two comparisons answer different questions.

| Decision | Intermediate before → after, µs | Final time without the occurrence / full at two placements |
| --- | ---: | ---: |
| b0 loop vectorisation | 48.34 → 36.08 | 1.12, 1.12 |
| b1 ordinary inlining | 561.47 → 33.59 | 44.67, 43.66 |
| c0 late loop unrolling | 15.00 → 11.17 | 1.39, 1.64 |
| c3 ordinary inlining | 68.54 → 13.15 | 24.13, 24.14 |
| h0 ordinary inlining | 155.00 → 154.63 | 8.33, 8.28 |
| g0 SLP vectorisation | 20.05 → 23.38 | 0.93, 0.91 |
| g2 loop vectorisation | 18.48 → 17.26 | Whole vector family removal 1.13 on the original mix |

* **Enabling work.** In b1, A still called a helper. Mandatory inlining exposed 20 non-LLVM call sites in the worker. Ordinary inlining eliminated them. c3 went from 15 to zero. The minimal [objects](data/objects.csv) contained 42 and 29 static calls respectively, versus zero under full. The early h0 comparison alone would have missed the benefit. Inlining exposes additional calls inside the worker and enables subsequent optimisation across the index build and query boundaries. Removing the memory family also cost 1.92× in h0.
* **Cleanup and resource compliance.** Adding ordinary inlining alone to minimal left 942 and 1,580 IR alloca instructions in b2 and b3. Both [guarded runs](data/guards.json.gz) faulted. The prologues probe beyond one page. Applying SROA alone next removed all those allocas. Early CSE, instcombine and CFG simplification without SROA also passed, leaving 36 and 54. Thus we have two sufficient remedies, with no unique mandatory cleanup pass. [Four-way controls](data/stack/) preserve the failures. The nine-step recipe using both remedies qualified on b2 and b3 only, with worst ratios 1.017 and 1.023. This diagnostic was outside selection.
* **Profitable or redundant depending on source.** b0 gained a width-four, interleave-four vector loop and ten static vpshufb instructions. Removing the vector family cost 1.11× in b0 and only 1.01× in b1. b1's scalar tail could still be vectorised. c3 still depended on loop transformation after explicit vector arithmetic. Removing the loop family cost 2.09×. The nine-step recipe was 2.01×. Its stores are valid because the output has room for every candidate and only the retained prefix is observable.
* **Harm in context.** Omitting SLP improved g0's mix at both placements. A 16-byte size difference and changed entry position accompany that intervention. The effect is on the resulting executable. We cannot assign it all to the new arithmetic instructions or generalise it to g2.

See the [stage dumps](data/traces/) and [factorial and order comparisons](replay.md#search-and-diagnostics). An immediate timing improvement, a smaller function and a shorter pass list each missed important effects elsewhere in the study.

## Did shorter pipelines transfer?

Selection used two development seeds, then three new confirmation seeds and a fixed full baseline. Each scope could choose from the same [39 policies](data/candidates.json.gz). The [assignments](data/frozen.json.gz) froze before reserve. Qualification requires every class at both placements to take at most 1.05× full. The shift is a new fifth regime per task. Columns show passes and worst observed ratio. Exact counts cases whose policy reproduced the full linked binary at both placements.

| Selection → evaluation | Original regimes | Shift | Exact |
| --- | ---: | ---: | ---: |
| Individual → own source | 10/15 · 1.122 | 14/15 · 1.052 | 5 |
| First source → development family including self | 8/15 · 30.149 | 13/15 · 30.956 | 3 |
| Family → development sources | 15/15 · 1.019 | 15/15 · 1.037 | 11 |
| Corpus → development sources | 15/15 · 1.022 | 15/15 · 1.005 | 13 |
| First source → independent hash and billing | 1/2 · 1.204 | 2/2 · 1.034 | 1 |
| Family → independent hash and billing | 2/2 · 1.000 | 2/2 · 1.000 | 2 |
| Corpus → independent hash and billing | 1/2 · 1.062 | 2/2 · 1.037 | 1 |
| Corpus → unseen direct lookup and prefix index | 4/4 · 1.000 | 4/4 · 1.000 | 4 |
| First source → four equivalent edits | 4/4 · 1.024 | 3/4 · 1.063 | 2 |
| Family → four equivalent edits | 4/4 · 1.008 | 4/4 · 1.004 | 3 |
| Corpus → four equivalent edits | 4/4 · 1.000 | 4/4 · 1.000 | 4 |

The six-step c0 policy qualified during selection, missed by 10.6% on one fresh class and cost up to 30× on c3. The family choices kept 101 steps for compaction, 113 for scan and hash, 114 for billing. The corpus choice often transferred by producing the same executable. Its independent hash miss fell just inside the threshold on follow-up. Keep the original score. [Transfer details](data/transfer.csv) include the actual policy and a sibling-activity sensitivity check. The bounded pool does not establish a minimum or exclude more transferable short recipes.

**Robustness remains unresolved.** All four first edits, including low-bit tests, index arithmetic and a reborrow, reproduced their parent's executable for every shared measured policy. The c0 donor policy missed the threshold on c0 and passed on its equivalent edit with the same executable. Four further private load-helper extractions on b0, b1, c0 and c3 preserved every full, family and nine-step binary. Only b1 minimal changed, from 3,044 to 3,042 reachable bytes and from about 85× to 75× full. Neither the scalar nor explicit decisions showed a reliable robustness advantage.

## What belongs in the backend?

The [independent backend study](backend/report.md) crossed four workers, three middle-end choices and eight backend settings. It used its own scalar/AVX2 scan pair and preset reductions. Its explicit implementation differs from b1. With full bitcode fixed, O0 lowering cost **1.85× on the scalar scan and 5.02× with AVX2**, a 2.72 interaction. Enabling the optimising allocation path at O0 reduced the penalties to 1.13× and 1.36× in the follow-up. The latter frame shrank from 536 to 48 bytes. Selection, legalisation, register assignment and ABI handling remain necessary. The profitable path also includes coalescing, scheduling and rewriting. The evidence cannot attribute that bundle's gain to greedy allocation alone.

All four post-allocation Machine IR restarts reproduced the objects. Three pre-allocation restarts did, with a small AVX2 encoding or allocation difference in the fourth. Virtual and physical register edits survived lowering and verification but neither established a speed benefit. Use those checkpoints for experiments. The different inputs and interventions preclude an additive percentage split between middle-end and backend.

## Did inspection and control help agents?

The [18 fresh sessions](agents/report.md) ran three blocks on each of two scalar starters with 80 seconds per session. A edited Rust with final output evidence, B also received pass-level evidence, C could additionally select and order up to twelve passes and edit LLVM IR. Their default was a separate short SROA-based pipeline. The objective was worst-class time against the full starter. Final contrasts use the agent study's pooled placement rule, with each placement checked separately for sensitivity.

| Task | A qualified | B qualified | C qualified | Median B/A worst score | Median C/B worst score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Compaction | 3/3 | 3/3 | 3/3 | 0.989 | 0.754 |
| Bitmap | 2/3 | 2/3 | 3/3 | 0.994 | 0.828 |

All six C finalists beat their paired B, qualified separately at both placements and retained qualification on smaller requests. They used explicit pass sequences. None submitted edited LLVM IR. The compaction agents paired AVX2 permutations with inlining. The bitmap agents paired source changes with loop vectorisation. Removing the key pass impaired each delivery. Applying the same recipes to the untouched starters missed the objective. **All six changed sources also qualified under full optimisation.** This supports offering joint source and pipeline search under a restricted default. We did not test whether that offer would help agents already working with full O3 throughout. Few sessions explicitly read the extra notes and none explicitly opened the detailed trace or diffs. Inspection alone had no consistent effect within this time budget.

## What to keep

1. **Default to ordinary optimised source builds.** Retain readable source choices and their correctness conditions. Preserve the original full compiler comparison. Standalone replay exposed a [real round-trip failure](replay.md#which-pipeline-are-we-comparing) on h2, and direct ordinary compilation was cheaper than our traced subprocess workflow.
2. **Make pass control available for diagnosis and joint search.** Preserve the input identity, target, executable checks, crucial remaining calls or vector operations, stack and heap limits, and per-class measurements. Recheck after a caller, source, compiler, layout or workload change. A recipe that crosses a budget needs a fallback. This experiment offers no reason to replace the general pipeline with the common 114-step list.
3. **Regenerate lower-level artefacts where possible.** Keep enough IR and machine snapshots to explain decisions and reproduce failures. Neither editing Machine IR nor storing a compiler dump earned a role as the maintained implementation here. The strongest new verification need concerns the link between a source contract and the resources of the actual lowered code.

These are sampled native results on one x86-64-v3 machine, with a small number of related lineages and two deliberately selected agent tasks. They leave semantic proof, other targets, long-term recipe maintenance and the value of sustained pass inspection open.
