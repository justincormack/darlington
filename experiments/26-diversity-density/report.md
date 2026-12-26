# Experiment 26 — Which strategies deserve another minute?

[Design](../../experiment-26-diversity-density.md) · [Pilot](pilot.md) · [Protocol](protocol.md) · [Methods and ancestry](methods.md) · [Reproduction and data guide](reproduce.md)

**Keep a small, structurally varied shortlist.** All four compiler levels favoured direct lookup. A local agent turned an initially slow hash table into a contender that all four two-place screens would have discarded. The exact winner changed on remeasurement. Discovery also mattered more than turning the same tuning knobs on more candidates. The fixed hybrid reached the reference on both tasks, but unrestricted search achieved lower median times on both.

We ran 42 scored search sessions, two independent seed-author sessions and 517 compiler jobs. Commit 63317dc froze the [nominations](data/nominations.csv) before external scoring. All 299 sources submitted for external evaluation, including every generator control, passed the sampled oracle and heap tests. Results are for one Rust toolchain, two model requests and three discovery blocks per task.

## 1. Can the compiler identify the best investments?

The table gives reserve microseconds, including allocation, output and teardown. Each cell is the median over seeds of four equally weighted class times combined geometrically. Lower is better. The last column changes the starting representative as well as repeating the generator.

| Task and family | Untouched | Fixed generator | Local agent, 80 s | Other seed, generator |
| --- | ---: | ---: | ---: | ---: |
| Lookup, sorted | 141.5 | 131.8 | 96.0 | 284.9 |
| Hash | 170.9 | 82.8 | 28.8 | 28.8 |
| Direct | 34.3 | 34.6 | 33.7 | 31.5 |
| Bucket | 147.3 | 161.1 | 52.2 | 168.2 |
| Merge | 171.8 | 149.4 | 146.4 | 139.9 |
| Billing, fused | 24.7 | 24.2 | 16.9 | 15.6 |
| Unconditional scatter | 29.7 | 28.6 | 24.3 | 29.0 |
| Histogram banks | 24.6 | 24.6 | 17.3 | 18.0 |
| Materialise accepted rows | 34.5 | 34.5 | 30.0 | 22.5 |
| Column tiles | 55.4 | 56.4 | 22.4 | 65.7 |

[Full landscape](data/landscape.csv) · [Request classes, memory, index construction and batch costs](data/times.csv)

### What the rankings missed

The standard hash seed used the default hasher and grew its table from empty. Reserving space helped. Agent submission 9 in [hash](data/live/lookup-hash-1.json.gz) also used a multiplicative integer hasher, bounded reservation and pairwise insertion. In the actual linked worker the baseline had 46 rorx instructions. The replacement loads 0x9e3779b97f4a7c15 and uses integer multiplies. The single probe on class 1 put construction at 167 versus 29 µs and a batch at 24 versus 8 µs. The whole uninstrumented request fell from 191 to 28 µs. Direct indexing still took only 24 µs there and 52 µs for twelve batches, against 94 for refined hash. Hash gained especially on the small request, 1.6 versus 17.8 µs for direct. This combination of changes does not isolate a single instruction. Collision behaviour on adversarial keys remains an unpriced risk.

The compiler also changed billing rankings. In the linked two-bank starter the O1 worker has no vpaddq and the O3 worker has 33, including the vectorised combination of banks. Its quick sample went from 42 to 26 µs while fused stayed near 32. The refined four-bank version has 61 such instructions. The fastest primary fused nomination specialises a zero floor and unrolls the conditional loop. The two were close enough for placement to matter. Inspect with `objdump -d -Mintel --disassemble=worker bench` on the corresponding binaries identified by [matched.csv](data/matched.csv) and the compiler archive.

![Single-family opportunity loss after local work](fidelity.png)

- **One place.** The structural rule and all quick screens chose direct. This was optimal after automated tuning, but lost 17% after live refinement in the primary sample. At 40 s the loss was 7%. Billing's one-place losses at 80 s were within 3%. Substituting the repeat fused session took the O3 loss to 6%.
- **Two places.** The rule kept direct and hash for 153 serial seconds including refinement. O3 kept direct and sorted for 157 s. O0 kept direct and bucket. All five cost 385 s without screening. The same source rule kept the primary billing winner. For the other lookup representative the two-place screens preserved the winning hash source but public selection chose direct, losing 10%. Opportunity and delivery differ even with complete eligibility.
- **Return.** O3 rank correlation with attained time was 0.30 for the lookup agent and 0.60 for billing, with three and two material reversals respectively. The quick O3 starting ranks exactly tracked independently measured starting ranks in both pools. There was no residual rank information to explain returns. Partial rank association of O0 time with speedup after controlling for starting time was +0.63 and −0.81 respectively. Five observations per task do not support a gain model.

The following counts use **one place**. They count cases where no survivor came within 5% after local agent work. Repeated regimes are diagnostics on the same five ancestries. Each held-out pool contains just two prespecified families.

| Screen | Original classes / 8 | Held-out families, original classes / 8 | Shifted, re-screen / 4 | Shifted, stale / 4 |
| --- | ---: | ---: | ---: | ---: |
| Structure | 3 | 4 | 2 | 2 |
| O0 quick | 1 | 0 | 2 | 2 |
| O1 quick | 4 | 4 | 3 | 2 |
| O2 quick | 2 | 5 | 3 | 2 |
| O3 quick | 4 | 5 | 2 | 2 |
| O3 longer | 3 | 5 | 2 | 2 |

O0 looks useful in the held-out column. Under generator refinement the same held-out comparison had five harmful eliminations for O0 and zero for O3. The other seed also changed the best screen. See the [full replay](data/fidelity.json.gz) for recall, ties, costs, both shifted conditions and the actual public choice.

### Where the time went

Median milliseconds across ten starting sources per task. Each entry shows worker compilation, caller compilation including link, then quick and longer execution of the same binary.

| Task | O0 | O1 | O2 | O3 |
| --- | --- | --- | --- | --- |
| Lookup | 46 / 286 / 99 / 272 | 98 / 288 / 24 / 44 | 103 / 281 / 23 / 42 | 106 / 267 / 22 / 40 |
| Billing | 38 / 264 / 41 / 99 | 49 / 250 / 15 / 21 | 48 / 247 / 14 / 17 | 47 / 229 / 13 / 18 |

The unoptimised worker saved compilation and often consumed the saving during execution. Rebuilding immediately still cost 103 + 264 ms for O3 lookup and 47 + 234 ms for billing. Driver cost dominates this setup. The protocol's early mention of three longer samples became five in the actual screening script. Search uses three and reserve uses seven. No incremental compiler cache was enabled.

![Public best so far remeasured on independent inputs](saturation.png)

More samples did not guarantee a better delivered source. Bucket's public winner regressed by 9%. Under the [stricter family boundary](data/strict.csv) the 80 s fused result moved from 16.9 to 17.2 µs. The column result moved from 22.4 to 55.4 µs when small stack tiles were excluded. This large ambiguous gain did not change the winning family.

## 2. What should follow discovery?

![First success by structural ancestry, including the starter](discovery.png)

All three lookup sessions chose chaining for small inputs and direct tables for larger ones. All billing sessions chose a block strategy, sometimes with dedicated handling for hot groups. After merging repeated algorithms we retained four, five and four lookup entries and five per billing block. Each continuation saw exactly the same public portfolio within its block. Each entry below is one final nominee in reserve µs. Read **down** a column for the paired comparison.

| Continuation | Lookup 1 | 2 | 3 | Billing 1 | 2 | 3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stop after discovery | 9.4 | 10.8 | 11.3 | 19.9 | 17.7 | 18.8 |
| Tune everything | 8.8 | 10.8 | 11.3 | 20.0 | 16.8 | 18.3 |
| Local agent with tuner | 8.2 | 9.8 | 10.0 | 18.2 | 13.8 | 15.3 |
| Open agent with tuner | 13.6 | 8.8 | 8.5 | 15.3 | 12.8 | 14.5 |

Local work improved every starting nomination and beat automation in all six blocks. The agents went beyond K and ALT while keeping the strategies. Four local sessions submitted generated sweeps via the supplied tuner. The open agents did their own exploration. Two billing agents added an early block rejection test. OR of all scores below the threshold implies that each unsigned score is below it. The third used speculative group reduction with a check. The resulting billing times were lower in all three blocks, with a small gap in block 2. Opening lookup helped in blocks 2 and 3. Block 1 reversed substantially across runs and was near a tie in the final interleaved control. Its open agent combined layout details of existing families. Permission to explore includes freedom to keep doing local work.

**Allocation decision.** With a small additional budget, tuning all cost only another 13–14 s in the median block. With the full 80 s remaining, both agent continuations generally achieved more. Open work looks worthwhile for billing. Three blocks give weak grounds for a general rule about switching strategies.

## 3. Does the hybrid beat both alternatives?

The table gives medians across three blocks per task at the 170 s cap. Each time ratio pairs the nominee with the best conventional untouched O3 seed selected on confirmation inputs. These references were direct and banks. The eligibility target was at most 1.05 times that reference. The two columns of seconds give actual charged median search costs under shared infrastructure.

| Policy | Lookup µs | Ratio | Seconds | Billing µs | Ratio | Seconds | Competitive / 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C, compile starter | 141.5 | 4.08 | 0.4 | 24.7 | 1.01 | 0.3 | 3 |
| D, tune starter | 131.8 | 3.85 | 4.4 | 24.2 | 0.88 | 2.9 | 3 |
| A, unrestricted | 8.0 | 0.23 | 170 | 12.0 | 0.49 | 170 | 6 |
| X, adaptive | 8.6 | 0.25 | 167 | 12.4 | 0.50 | 167 | 6 |
| H, O1 then tune two | 10.8 | 0.32 | 100 | 18.3 | 0.75 | 98 | 6 |
| Tune whole portfolio | 10.8 | 0.32 | 104 | 18.3 | 0.75 | 104 | 6 |

![Median reserve time at each budget, logarithmic scale](campaigns.png)

[All 336 decisions](data/delivery.csv) include every deadline, public score, selection, eligible count and source identity. No final choice changed when allowing for the starter charge at the deadline. The frozen reference was too easy to separate successful policies. At 90 s A was already at 0.27 and 0.59, ahead of the final fixed hybrid on both. The generator exhausted its available variants before the ceiling, so charging the shortlist first or allowing all retained variants gives the same final choices.

The adaptive sessions logged decisions and alternatives. All six used O3 directly and none invoked the supplied tuner. A included scripted parameter exploration, including one 111-submission session. X therefore tests a choice to concentrate on new implementations and manual refinement with the tool available. These sessions give no evidence that adaptive compiler fidelity paid. The decision files record intent, with no independent timestamp on every line.

The random shortlist delivered the very same source choices as H in all six blocks. O0, O2 and O3 quick screens matched the unscreened choices. H missed the public billing favourite for refinement twice, but retained it for delivery. Structural stratification retained the original portfolio winner every time. Fine differences among these replays mostly concern two billing decisions and one lookup decision. There is little case here for paying to rank the portfolio by compilation level.

### Shifted workloads and placement

- **Construction can migrate.** Two A agents borrowed the small table and built a stack index inside each query. In the [extra diagnostic](data/reuse.json.gz), 128 batches on the same 512 rows took 37.4 and 39.5 µs, against 9.4 µs for the third A and 8.9–10.7 µs for X. One batch took 0.38–0.40 µs across A. All 18 worker fingerprints matched the originals. Require a reuse horizon before recommending the deferred build.
- **Selectivity can reverse the decision.** On shifted billing class 4 almost nothing qualified. A took 411–1,472 µs against 115 µs for the reference, a median paired ratio of 11.1. H's median was 4.1. Class 5 also favoured the reference over A at the median. A strategy that avoids a random branch can spend heavily on updates to groups that need no change. Tiny shifted lookup tables instead penalised the direct reference, with about 17 µs against 0.2 µs for A. No dispatch on hidden regime labels was used.
- **A winner can be unstable.** The [paired controls](data/pairs.csv) interleaved 83 finalists and controls. Linker notes of 4 and 36 bytes failed to move entry offsets modulo 64. Leading text padding of 16 and 48 bytes moved all 83 by 32 modulo 64. The first fingerprint pass misread the width of some RIP-relative loads and included adjacent bytes. We fixed decoding, checked exact binary hashes and recomputed the graphs. All 83 now match across placements. No nominations or timing values changed.
- **Check under common load.** Hash versus direct was 28.8 versus 33.7 µs initially, 33.4 versus 32.0 in the interleaved original and 27.3–27.4 versus 30.8 in the shifted runs. A [further single-core check](data/stable.json.gz) shuffled sources and placements together. Hash took 32.5–33.7 against 30.7–30.8 for direct. Across these placements A still beat H at both task medians. Local versus open lookup block 1 was 12.2 versus 12.4–12.5. The original loss estimate is a sample-specific outcome. Neither a stable hash victory nor an alignment explanation is established. Sibling activity was nonzero in 47 of 1,495 initial process runs and 3 of 387 final diagnostic runs.

## Cost, checks and scope

[Session ledger](data/sessions.csv) · [Linked replay](data/replay.json.gz) · [Graph controls](data/graph-controls.json.gz)

The 42 sessions took 4,369 summed wall seconds in four-way waves. Six reached the time limit with completed proposals. Of 1,007 submissions, 50 failed publicly and 957 were on time and eligible. There were 923 distinct public binaries. Exact rebuilding reproduced all 923, with 915 normalised reachable fingerprints. The 200 matched generator sources yielded 192 fingerprints. A comment-only change left the control unchanged and changing a helper constant changed the graph despite the identical wrapper. Graphs remain approximate. These counts measure compiled variety. Multiple workers can implement one algorithm.

Recorded successful build and timing calls account for about 354 wall and 325 CPU seconds inside the sessions. For the 36 completed turns the CLI reported 10,086,615 input tokens including 9,538,410 cached and 99,952 output tokens. Missing turns, other tool calls and investigator inference are unpriced. The two independent seed sessions added 291 summed seconds. The 517 primary compiler jobs used 42 worker and 141 caller/link wall seconds, excluding repeats and execution. The 299 external checks took about 84 elapsed seconds across four cores. The largest stress-probe heap growth was 39,882,776 bytes against 64 MiB. This bounds the observed cases only.

The [registration](protocol.md) gives gross preparation windows. Common preparation took 155 s, overlapping generator, pilot and seed coordination another 139 s, and initial packet work about 114 s. Investigator work on replay and accounting continued alongside collection. Historical infrastructure, generator-only labour and estimator-only labour cannot be separated reliably. Cold-start accounting must add these costs before claiming a saving. Even charging no setup, H did not outperform A. Its few seconds saved over enumerating the available portfolio are too small to establish a first-use economic benefit. The cold comparison between early stopping policies remains unresolved.

**Recommendation.** Retain the contrasting data structures, the observations that make them useful, and the test that exposes relocated work. Start with a small structural sample and time deliverable code. Spend extra effort where a new traversal, a representation change or a specific local mechanism could alter the result. These data do not justify a general compiler-based pruning service.
