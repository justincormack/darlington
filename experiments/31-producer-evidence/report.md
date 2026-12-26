# Experiment 31 — Who should establish the meaning of machine state?

[Plan](../../experiment-31-producer-evidence.md) · [Registration and deviations](registration.md) · [Sources](src/) · [Results by worker](data/delivery.csv) · [Reproduction](reproduce.md)

**One producer equation was worth having. Recording equations for every implementation did not pay for itself in this run.** With manual repair available, independent reconstruction and producer-assisted checking delivered exactly the same 11 of 16 intended builds. Supplying facts cut manual session time by 39.9 seconds and cost 44.2 seconds to record. Including validation and the same independent reviews, the totals were **581 and 585 seconds**. Four seconds is too small to rank the methods given single agent sessions and variable scheduling.

For one assembly worker the author recorded that a register counted groups of two, even though each iteration processed four pairs. The logical equation worked across register renaming. It saved about 36 seconds across both builds. One extra inference rule then recovered both builds without help, after we had seen the answer.

The most expensive step in delivering a successful argument was the independent review. The largest limit on coverage was the instruction checker. Two of the five shared misses needed vector semantics. The other three involved scalar instruction rules or loop boundaries.

## What was compared

Eleven independent CLI authors implemented [adjacent-word transitions or bitmap prefix construction](../../experiment-31-producer-evidence.md#312--fresh-workers). Each produced one source and one [pre-build logical record](data/authors/). We froze their work before compiling, generated a second lowering or changed assembly, and used two linked placements per build. A delivery requires both placements. The changed build is a maintenance observation on the same author, even when its bytes change.

The **intended set** is three primary blocks, each with one compiler-lowered worker and one assembly worker, plus one such transfer block. The original Rust authors chose inline assembly. We retained all three separately and commissioned ordinary Rust on the same assignments. This correction was registered after a dry run on the original eight, before the ordinary Rust authors started. No worker was discarded for being slow or unsupported. H1 used four-way unrolling on its scalar assignment. Matching is by task and assignment, with different realised loop shapes.

| Route | Starting evidence | Where new work was allowed |
| --- | --- | --- |
| A | ABI, contract and linked bytes | Automatic inference and validation |
| B | A | Fresh independent reconstruction on misses |
| C | Logical equations recorded at source freeze | Attempt matching expressions first, validate, then fall back to A |
| D | C | Manual binding or repair on misses with producer records and source |

D used a fresh agent with the producer's archived commands, source and equations. This tests a **handoff**. It does not measure the private memory or speed of the original author returning to their own work. All reconstruction sessions used isolated packets by protocol. No agent could change the validator. Assembly authors could already see their own register choices. Recording time is elapsed from source snapshot to evidence snapshot. Authors knew the request beforehand, so some thinking could be charged to common implementation time.

## Coverage and cumulative cost

| Intended set | First build / 8 | Changed / 8 | Recording s | Manual s | Checking s | Review s | Total s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 3 | 3 | 0 | 0 | 2.40 | 196.97 | 199.37 |
| B | 5 | 6 | 0 | 196.66 | 3.54 | 380.70 | 580.90 |
| C | 4 | 4 | 44.23 | 0 | 3.00 | 265.09 | 312.32 |
| D | 5 | 6 | 44.23 | 156.73 | 3.32 | 380.70 | 584.97 |

A and C bought different coverage. B and D reached the same first five at 279.5 and 301.4 seconds respectively. Their next six cost 301.4 and 283.6 seconds. Within the primary six alone they delivered 7/12 for 416.2 and 418.4 seconds. On the bitmap transfer they delivered 4/4 for 164.7 and 166.6 seconds. [Cumulative observations](data/cumulative.csv) charge failures and preceding work in a fixed order. They describe a serial accounting of parallel sessions.

Including all three inline-assembly workers, B and D each delivered **17/22**, costing 785.1 and 805.8 seconds respectively. A delivered 10, C delivered 12. The additional cases increased the cost of routine recording without increasing its coverage advantage. There were no B-only or D-only wins at the final caps.

### Where the time went

Each cell below gives the successful routes in the first and changed builds. The final columns give seconds to first confirmed delivery for B and D, including capture where applicable, submission, recheck and the entire shared review. A dash means neither reached the goal. All B/D misses were early stops at a stated limitation. None exhausted the budget.

| Block and worker | Original → changed | B / D first | B / D changed | Decisive observation |
| --- | --- | ---: | ---: | --- |
| 1 · R1 Rust | — → BD | — | 61.6 / 63.4 | O3 vectorised. O1 used eight scalar steps and a new tail index |
| 1 · H1 assembly | ABCD → ABCD | 35.5 / 40.8 | 34.5 / 34.5 | Index and rounded bound were inferred again after swapping registers |
| 2 · P2 LLVM IR | — → — | — | — | A backward exit to a shared return was mistaken for an iteration |
| 2 · H2 assembly | ABCD → ABCD | 36.1 / 40.6 | 29.3 / 29.3 | Two-step carry and saved odd bit were inferred |
| 3 · R3 Rust | — → — | — | — | O3 vectorised. O1 exposed a saved-register modelling error |
| 3 · H3 assembly | BCD → BCD | 53.0 / 41.6 | 47.4 / 33.1 | Same logical scale, different physical register |
| Transfer · RT Rust | BD → BD | 61.2 / 59.2 | 34.9 / 34.9 | Separate cleanup bases and tail index required manual binding |
| Transfer · HT assembly | ABCD → ABCD | 33.9 / 38.9 | 29.2 / 29.2 | Count and two advancing pointers remapped automatically |

[Deadlines](data/checkpoints.csv) use 60, 180 and 300 seconds initially and 60 and 120 seconds after a change. RT crossed the first 60-second checkpoint for D alone by less than a second. Both reached it by 180. R1 at O1 required the second checkpoint for both. All remaining successes were available by 60. Acquisition time through submission and total session time differ because agents also wrote a final response. [Delivery records](data/delivery.csv) include both.

### The useful equation

[H3](src/H3.S) computes m = n − 1 on the nonempty path. At the header i is a multiple of four. RSI saves m modulo four for cleanup. R8 starts at floor(m / 2), decreases by two and branches back if at least two groups remain. The author supplied `(m-i)//2`. Fitting one counter per four-pair block missed the extra group when two or three pairs remained. The validator had to establish the actual quotient, continuation flags, cleanup count and adjacent contributions from entry. Merely showing that RSI survived the loop would leave the meaning of the last one to three iterations unexplained.

The [changed worker](src/H3v.S) put that count in R11. The old register map failed. C automatically found the new binding with the same equation. B's old physical map failed too and its agent repaired it again. Through both builds H3 consumed 111.0 seconds under B and 74.7 under D, including the 6.1-second record and equal review. The source-only reader needed 49.6 seconds to initial confirmation versus B's 53.0 and D's 41.6. In the other controls R3 remained outside the checker and P3 already passed automatically. There is too little evidence to price familiarity separately.

[Fresh-process ablations](data/ablate.json.gz) tested 22 builds with full records, none, or each of four classes withheld. Removing the counter class changed only H3 and its derivative. Removing carry, cleanup or other **hints** changed no decisions. Some records duplicated a remainder under two headings. In contrast, all 188 one-register omissions from accepted B/D maps, excluding sums, lost validation with inference disabled. These include repeated maps. An assertion can be necessary at the checking boundary while its source hint is redundant.

### What survived a change

Four of the eleven build pairs had identical shared-object hashes at like placements (P1, P3, PT and RT). The former three used inline assembly. B and D could replay exactly those four of their eight initial successful maps unchanged. The other four were edited assembly. Automatic recovery rebound H1, H2 and HT, and the producer equation additionally rebound H3. Ordinary Rust changed from SIMD to scalar on R1 and R3. The source equations described one or four steps, while the scalar main loops processed eight. None of these compiler changes yielded a new automatic win from the source record. Both placements agreed throughout. The controlled 32-byte shift changed addresses, while register mappings used offsets relative to the function.

For [RT](src/RT.rs) the source induction variable counted words. The lowered cleanup started a new index at zero and kept two adjusted bases. The successful [independent map](data/jobs/RTB.json.gz) related that index to total progress by subtracting the rounded main length. A [debug-info rebuild](locations.py) produced identical worker text. Direct DWARF locations recovered x, y, i and sum at the main header and only sum at cleanup. The partial map failed. Those entries agreed with the complete checked map on the timed binary. Build and extraction took about 0.06 seconds. This one case suggests a cheap source of candidates with incomplete coverage.

## What was established

The [common validator](check.py) decodes the worker from the exact linked ELF, starting at the System V interface. It symbolically executes reachable branches between headers, treating each asserted state as a goal on incoming paths and as a premise for the next step. It checks progress, bounds, the source of each carried or reloaded word, ordered contributions, conditional flags, stores, stack and return. Missing values, impossible constraints and unsupported forms fail closed on these inputs. [Inference](infer.py) fits proposals to synthetic observations. No synthetic count is used to prove a real population count.

The [Lean model](model.md) proves the prefix arithmetic and the connection to adjacent pairs and bitmap counts. The Python model interprets an ordered POPCNT on the correct word or XOR as the difference between consecutive prefixes. It tracks word provenance separately from integer arithmetic. The connection between those rules and Lean is manual. We trust Capstone, the implemented instruction semantics, Z3, executable loading, normal nonwrapping buffers and disjoint writable storage and stack. The study does not establish a verified compiler, executable decoder or general x86 semantics.

* The [pilot](pilot.py) reproduces a retired version's false acceptance of a zero-word branch. Independent review caught it before scoring. The frozen checker refuses unsupported tests on symbolic word tags.
* [Fault controls](faults.py) rejected six bad programs, including incorrect carry, loss across block boundaries, excess read, misplaced store and clobbered ABI state. Both valid variants passed. Six invalid or incomplete binding controls also failed. The [raw results](data/faults.json.gz) distinguish a rejected assertion from a rejected implementation. No false acceptance was observed with the frozen version.
* All 22 worker builds passed [native tests](native.md) at both placements. The [independent reviews](data/review/) accepted all 17 delivered builds. [GDB probes](trace.md) found a consistent progress witness at all 2,080 sampled stops in 36 map and placement runs. [Replay](replay.py) checked the extra progress constraints and reproduced 116 distinct primary receipts. Sampled agreement cannot rule out checker defects.
* The simple locator takes every backward direct branch target. Inspection found spurious cuts at offset 8 on P2 in both builds and 61 on R3 at O3. Each is a shared exit. The frozen validator enforced its own cut set, so providing independently corrected boundaries in the main run was impossible. This deviation conflates location and checking on P2. R3 at O3 also uses unsupported vector instructions.

### After exposure

[Separate diagnostics](diagnose.py) on the same bytes explain the misses. These are mechanism probes without fresh independent admission.

* Add a candidate for counters measured in half-blocks. Both versions of H3 pass without hints. The original automatic advantage was relative to a small dictionary and a deliberately unusual assignment.
* Skip NOP operands before computing liveness. The segment prefix on a long alignment NOP no longer hides the scalar P1 map. Both versions pass. R1 at O1 still needs a cleanup relation.
* Ignore a back edge to RET as a cut and implement the observed low-byte TEST masks. P2's manual maps then pass at O3 and O1 after dropping that spurious header. Constrain initial saved registers to machine width as well. Both submitted R3 O1 maps pass. The old checker compared a restored 64-bit value with an unbounded integer on a path that skipped the loop. This was a false refusal.
* R1 and R3 at O3 use AVX2 lane alignment, shuffles and vector population-count reductions. Extending those semantics was outside the frozen scalar comparison.

## Which performance choices were available?

[Pair measurements](data/native-pair.json) · [Bitmap measurements](data/native-bitmap.json) · [Per-deadline choices](data/checkpoints.csv). Lower is better. Each score is the largest median paired time ratio against the scalar baseline over short, tail and streaming calls at both placements. The baselines are outside the search. All classes retained 11 warmed paired rounds on an AMD Ryzen 7 255. The full records include absolute ns per call, median absolute deviations, individual batches, addresses and excluded rounds.

| Task and build | Best tested | A | C | B and D by final deadline |
| --- | ---: | ---: | ---: | ---: |
| Intended pairs, initial | H3 0.716 | H1 0.736 | H3 0.716 | H3 0.716 |
| Intended pairs, changed | R1 0.687 | H1 0.738 | H3 0.717 | R1 0.687 |
| Bitmap, initial | RT 0.843 | HT 0.897 | HT 0.897 | RT 0.843 |
| Bitmap, changed | RT 0.844 | HT 0.895 | HT 0.895 | RT 0.844 |

Adding inline assembly changes the first pair winner to P3 at 0.714 for every route. Its difference from H3 is inside the observed short-call variability. On the changed pair builds P3 at 0.712 leads the automatic routes. For scale, R1 at O1 took 3.6 and 4.4 ns per short call at the two placements and 29.6 and 29.8 μs on streaming inputs. The largest runtime cost of automatic-only admission here was losing the Rust bitmap worker. The ranking measures choices in a fixed portfolio. A different search process could change the portfolio.

## Accounting and limits

The totals above measure recurring work with the tools available. We charged an automatic attempt even when its proposer failed, controller rechecks at both placements, manual work through session exit and review for every beneficiary. A review session covered all accepted maps for one build, with route labels withheld. Each beneficiary pays that session in the comparison. The [actual experiment account](data/costs.json) counts it once. Even byte-identical second builds received fresh reviews, which increases serial cost equally for B and D. Machine time inside a manual submission is already inside session wall time. Timed checking excludes interpreter startup. Across the full portfolio B and D used 4.34 and 4.09 controller CPU seconds. The largest observed process peak was about 76 MiB.

* Common source time through freeze was 175.3 seconds for the intended eight, 278.7 for all eleven. First and changed corpus builds totalled 0.57 s in the measured build script. Native measurement elapsed was 18.3 s and trace collection 5.6 s. The initial exploratory builds, diagnostic probes and repeated replays are outside those figures.
* With common source time added, the intended B/D subtotals become 756.2 and 760.3 s. Preparation from start to the first freeze occupied 555 elapsed seconds including overlapping tasks. The Lean model, native harness, trace development, dictionary, checker, calibration and packet design were shared or interleaved. For a coarse cold-start account, take that window once as sunk setup for both routes, add 50.3 s of subsequent ordinary Rust source work, then add the route costs excluding any capture already in the window. That gives about 1,186 s for B and 1,162 s for D. This convention charges B for producer work already done during the joint setup, making D look cheaper. It describes the actual shared start and cannot price independent cold starts. Isolated setup costs by route were not measured. In particular, we cannot resolve a four-second difference by assigning a fraction of that interval to the record format.
* Intended B and D maintenance jobs used 634,526 and 466,409 input tokens and 2,469 and 2,061 output tokens respectively. Those figures exclude pre-build recording, for which only combined author-session token counts exist. CLI elapsed is a proxy for effort. Session launch, caching and scheduling varied. The [retired login trials](data/login/) took another 255.9 seconds summed across eight sessions. They are included in experiment costs and excluded from matched results. Coordinator inference, isolated human time and monetary costs are unknown.

## Decision

**Recover ordinary facts automatically. Keep the smallest checked equation that explains a recurring miss.** Cache physical maps for exactly matching builds and try rebinding before another manual session. The special counter justified keeping an example and a regression test. These observations give little reason to require every author to maintain a register map. The small number of authors, one target, unequal loop shapes, known exposure to the scaled-counter problem and the use of producer handoffs all limit the conclusion.

The next useful test would keep the ordinary Rust AVX2 output fixed and compare the cost of establishing one reusable checked rule for lane rearrangement and reduction with proving each vector loop separately. Include the initial instruction semantics, negative controls and independent review. This would test the two remaining unsupported implementations after the scalar diagnostics and address the largest cost of successful delivery.
