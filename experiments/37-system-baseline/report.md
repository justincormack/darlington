# Experiment 37 — Allocating optimisation effort in redb

[Registration](registration.md) · [Selection](selection.md) · [Reproduction](README.md) · [Work logs and forecasts](evidence.md) · [Source review](review.md) · [Checks](checks.md)

**Accept [B1 CP3](workers/B1cp3.patch) as the next research baseline.** It reduced weighted CPU cost by **19.0%** on fresh inputs, with savings of 18.2% and 19.8% on two independently constructed database populations. Every nominee confirmed a material benefit. Supplying an initial profile did not consistently improve the result in these two pairs. The clearest benefit came from pursuing interactions between lookup, page ownership and iteration after a promising first change disappointed.

## The decision that mattered

Could a fresh worker find a worthwhile opportunity in a 28,410-line storage library, estimate its system impact and decide when to stop? All four workers and a separate assessor ranked the **same fixed-width search** first. Each worker's first delivery fell short of the registered 5% saving. The better use of the remaining budget was to follow the change through the caller, especially its effect on ordered scans. Every first checkpoint made scans more expensive on evaluation. Continuing to work on the number of comparisons alone would have missed that cost.

The case is [redb 5.0.1](https://github.com/cberner/redb/tree/5b78ec8227d473b9db7cc85e91befc460df82c98), with a new sequential embedded client. The scope includes real transactions, tree and cache accesses, file I/O, immediate commits, reopen and separate recovery checks. The sample workloads are deliberately legible from source. This makes it a relatively easy case for discovering call frequency and a harder one for predicting machine behaviour. Synchronous storage made the lifecycle boundary practical. It leaves background compaction, long-running services and general concurrency open. [Fjall](selection.md) is reserved for independent validation.

## What the budget bought

Numbers are **percentage reductions in weighted lifecycle CPU cost** against the same unmodified reference, higher is better. The score takes the median paired ratio for each class and population, averages the two populations, then weights point 40%, range 25%, churn 30% and a small durable control 5%. Those weights express a hypothetical objective. They do not estimate elapsed-time savings or a production traffic mix.

| Block and worker | Initial profile | Evaluation CP1 | CP2 | CP3 | Confirmation CP3 | Within-population resampling interval |
|---|---|---:|---:|---:|---:|---:|
| 1 · A1 | No |4.2|10.6|13.5|13.6|12.7–15.1|
| 1 · B1 | Yes |−0.1|8.6|21.1|**19.0**|17.4–20.7|
| 2 · B2 | Yes |2.9|11.2|16.2|14.6|13.3–16.0|
| 2 · A2 | No |3.1|9.0|16.6|16.4|15.2–17.5|

[Evaluation scores](data/evaluation/scores.csv) · [Guardrails](data/evaluation/metrics.csv) · [Confirmation scores](data/confirmation/scores.csv) · [Confirmation guardrails](data/confirmation/metrics.csv)

Each checkpoint had 112 timed traces across four classes, two populations, seven paired repetitions and two arms. All 12 independently rebuilt binaries matched the corresponding worker development images. Each worker chose CP3 before evaluation disclosure, and CP3 was also its best eligible checkpoint. The hindsight selection gap was zero for all four. The scoring rule selected B1 CP3 in commit 20d379c before confirmation. The B1 CP1 control exceeded the CPU cap as well as failing the objective. No other first checkpoint met the materiality threshold. All second and third checkpoints passed evaluation.

The first eligible version in hindsight was committed after 134, 128, 186 and 140 seconds for A1, B1, B2 and A2 respectively. Including time to see development evidence of a material gain gives approximately 145, 148, 175 and 158 seconds. B2 measured before tagging its checkpoint. All four used the three-round cap well before the 30-minute backstop. [Investigation](evidence.md) used about 466 aggregate seconds, implementation 305 and validation, waits and recording 483. The gross four-worker elapsed sum was 1,256 seconds. Work interpretation is bounded by self-reported times, differing worker exploration and a shared host. C took another 109 seconds, the blind component forecast 19 and independent source review 85. No token or monetary costs were inferred.

The profiled worker led by 5.4 percentage points in block 1 and trailed by 1.9 in block 2 on confirmation (differences before rounding). Both conditions could profile freely after their first ranking. In block 1 B spent an extra three seconds to reach initial material evidence. In block 2 B took 17 seconds longer. These small timing differences include contention. No reliable profile advantage is established. In particular, supplying profiles did not cause discovery of the top opportunity. B1 and B2 both singled out guard cost, but B1 used inlining while B2 boxed uncommon mutable state. Two repetitions cannot distinguish an effect on strategy from individual variation. The scorer also ran all A versions before B versions. Pairing each with an adjacent reference limits drift within a comparison, but operating conditions can still confound a difference between groups.

The extra packet was a 7 KB excerpt from four development perf runs, about 0.3 seconds of instrumented client operation plus population construction, perf/reporting and interpretation. No separate packet preparation timer was kept. It is cheap enough to try selectively. Here a fresh profile after each structural change or a check for a displaced bottleneck looks more informative than a larger initial packet, a hypothesis for a later study.

### Why the first forecast missed

A1 CP1 was chosen by a fixed replay rule. In [the nested observation](nested/results.md), replaying the same 576,000 branch and leaf searches per population saved about 69.5%. The independent prediction was 45 ns saved per request through the caller and 10.9% system-wide. The real table path saved about 23 ns. Point lifecycle CPU fell 12.7%, but range CPU rose 5.6% and the weighted saving was only **4.2%**. In this case the observed gain fell below even the forecaster's 4.9% lower scenario. A cheap model found the right place to look but could not support an acceptance decision.

A1 CP1 already cut point branch misses from about 1.18 million to 0.16 million. Later versions cut instructions while branch misses stayed similar. The most striking within-worker change was B1 CP2 to CP3. Point cost barely moved, whereas range went from **9.5% worse to 37.4% better**. That 46.8-point swing in a class weighted at 25% accounts for about 11.7 of the 12.6 percentage points gained overall. The [source](workers/B1cp3.patch) exposed guard construction, iteration and leaf access to the optimiser. Inlining, code motion and placement remain entangled. The causal unit here is the patch as built.

## Independent confirmation and storage costs

| Class | Reference → B1 CPU ms | Paired CPU saving | Paired elapsed saving |
|---|---:|---:|---:|
| Random points |34.90 → 26.19|24.4%|20.8%|
| Ordered ranges |18.85 → 12.00|36.0%|6.5%|
| Growth and churn |69.74 → 68.09|2.4%|3.4%|
| Small durable control |2.75 → 2.95|−9.2%|0.2%|

Absolute figures average the two [population medians](data/confirmation/lifecycle.csv) separately. Savings use the registered paired estimator. A small durable control CPU regression passed the 12% limit and reversed direction from evaluation. Treat it as a deployment risk. Text increased from 1,439,346 to 1,452,882 bytes (+0.94%). The [preserved checks](checks.md) include 458 common tests per nominee. B1 adds two denied Clippy findings for forced inlining to 18 on the baseline. It is suitable as an experimental fork and would need lint review before upstream use.

Churn includes eight bursts, 80 ms of intentional idle time and immediate commits. Both versions wrote about 33.1 MB per trace, **8.41×** logical bytes at the Linux process accounting layer. File growth was 24 KiB on one population and zero on the other, identical across arms. Even points wrote 72 KiB on close/reopen across the lifecycle. Churn retained about 12 MiB RSS after the bursts. Sampled high-water and current RSS are approximate and sometimes differ by a few pages in the unexpected direction. Peak ratios changed by less than 1% in every class. Across idle windows median process CPU totalled about 0.8 ms and median extra writes were zero. First close after churn took 19.3 versus 13.2 ms, reopen with probe 0.92 versus 1.49 ms. Median open after process exit was 15.6 versus 16.4 ms in a very small sample. No evidence of a material saving from deferred work. These checks cannot exclude unobserved OS or device work after close.

**Interference mattered.** The pilot's duplicate builds differed by only 0.35% weighted CPU. During scoring an unrelated build reached the measurement core. The [interruption record](interference.md) explains the discarded partial matrix, revised external activity gate and temporary disk exhaustion. Another 18 evaluation and 8 confirmation population blocks were rejected by external activity alone. The retained 1,344 evaluation and 448 confirmation traces had no observed gate violation. Wall time for the slowest individual trace was 1.86 s during evaluation and 0.29 s during confirmation. CPU and elapsed gains differ substantially. Bootstrap intervals describe timing uncertainty within these histories only. They cannot correct shared-host effects.

The post-decision [linker-note diagnostic](data/layout/) gave 16.2–21.6% CPU savings over four builds on one development population, with only three pairs each and concurrent build activity possible. It failed to vary hot function alignment meaningfully. Reference get moved by 64 bytes, the changed get stayed put. This supports broad repeatability across these builds only. It leaves alignment sensitivity open.

## When would this repay its cost?

[Cost calculation](economics.py) records **about 1,000 CPU-seconds** of campaign work. It includes 205 for release builds, 17 for extra key-order challenges, 605 for evaluation including 536 for fresh finalist builds and tests, 22 for confirmation, 130 for discarded runs and about 21 for the duplicate pilots and one reference build. Tests ran in parallel. The twelve clean checkpoint builds took 4.7–5.0 seconds each on this machine versus 4.64 for a duplicate reference. These are single builds. There is no reliable estimate of incremental build impact. Controller checks, worker-side compilation and testing, some preparation, diagnostic runs and inference are outside this CPU subtotal. It is a lower bound on this whole comparative campaign, not the marginal cost of shipping B1.

| Deployment batch, traces in point/range/churn/control order | CPU ms saved | Saving | Batches for recorded CPU cost | With another 1,000 CPU-s for future builds and validation |
|---|---:|---:|---:|---:|
| 1 / 1 / 1 / 1 |17.01|13.5%|58,794|117,589|
| 4 / 4 / 1 / 1 |63.70|22.2%|15,699|31,397|
| 1 / 1 / 8 / 1 |28.55|4.6%|35,027|70,055|

These scenarios add absolute class costs for equal amounts of completed work between versions. Different rows have different batch sizes. A deployment dominated by the control might never repay positive overhead. The churn-heavy case is sensitive to a small, uncertain churn difference. The CPU account cannot pay for agent time without explicit prices. The first session work on selection and commissioning spanned about 330 s to worker release, including pilot and tooling. Independent scoring occupied much less machine time than wall-clock wait. From the initial evaluation to the end of confirmation took roughly 57 minutes including external delays. Measured comparison blocks, including discarded ones, occupied about 14 minutes. No reserved host was available throughout.

## Next decision

Proceed to a narrow **Experiment 38 on composition**. Use the two opportunities exposed here, point descent and range traversal, with both the base library and the accepted delivery retained. Separate search and numeric conversion changes, page ownership transfer, and range guard / cursor handling. First measure reference, lookup only, range only and both on a fresh workload. Shared accessors and monomorphisation make the interaction plausible. A change that is good for random probes can hurt iteration. Include expensive comparators, tiny or equal-heavy searches, alternating scan ends, and a removal-heavy case that charges B2's boxed deferred state. Preserve old snapshot and error outcomes across all combinations. Use actual callers to test whether a narrow inlining policy is enough before carrying broad compiler directives forward.

Keep Experiment 39 for workload evolution. The next measurement investment should be a reserved host or known exclusive window and a lightweight record of paired runs and external activity. Retain the harness and reference, oracle, patches, failed early results and workload assumptions. There is little evidence here that a large profile archive, a new representation or a formal model of the whole library would have improved prioritisation. Do not spend the independent application or future partition on exploring this result.
