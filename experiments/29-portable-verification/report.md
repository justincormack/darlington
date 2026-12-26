# Experiment 29 — Portable correctness evidence across optimisation strategies

[Plan](../../experiment-29-portable-verification.md) · [Proof effort](proofs/report.md) · [Fixed compaction](compact/report.md) · [Bitmap and stack](native/report.md) · [Open search](search/report.md) · [Fresh library](search/supplement/report.md)

**Reuse worked. Requiring a particular way to organise the proofs cost time.** Every one of 45 maintenance proofs depended on an earlier theorem. Direct authors also factored out reusable arguments and finished the whole sequence first in all three matched blocks. The most portable result was a proof about four consecutive words. It applied to the permutation tables in 46 newly optimised binaries. The original instruction checker could establish how the loop used those tables in **zero of 46**.

For Darlington, keep the prefix, permutation and bitmap arguments and the ability to recheck specific build properties. The next useful investment is in recognising equivalent operations in independently generated machine code. The measured benefit of prescribing a proof architecture or a compiler pipeline was small or absent.

## What we compared

The proof comparison held executables fixed and varied the Lean proof method. The second gave fresh agents a running Rust implementation, ordinary full optimisation and a limited time to improve it. Each comparison used a uniform admission rule within its own arms. **The search admitted weaker native evidence than the fixed comparison.** There is no performance curve here for fully verified machine code.

![Three matched proof blocks and three independent optimisation blocks. Direct has the shortest cumulative proof times. Charging preparation makes C fall back at 50 seconds in each block.](comparison.svg)

Left shows initial and maintenance proofs for direct authors (I), executable families (P) and portable block contracts (E). Right shows Rust (A), Rust plus compiler and representation control (B), and the same controls with inherited proof helpers (C). The extra C row charges setup to each fresh start. Every point includes a valid delivery or the common fallback. Block numbers pair observations **within** a panel only. [Plot source](compare.py) · [Proof times](proofs/data/audit/matched.csv) · [All search scores](search/data/curves.csv)

### Cost of proof on identical implementations

Three initial and five maintenance targets per sequence covered conditional, unconditional and packed stores, then independent changes to predicate, encoding and write extent. The initial author had 120 seconds. A fresh maintainer received the accepted work and 110 seconds. Three additional inherited controls brought the total to 21 sessions. The [registration](proofs/registration.md) allowed ordinary factoring in the direct arm. Everyone received the same statement of what it means to extend an ordered prefix.

| Route | Initial work, s | Maintenance, s | Through acceptance, s | Full sessions and packets, s |
| --- | ---: | ---: | ---: | ---: |
| Direct | 112.52 | 118.56 | 231.07 | 263.79 |
| Parameterised family | 140.19 | 145.26 | 285.46 | 316.25 |
| Portable contract | 124.63 | 141.81 | 266.44 | 300.46 |

These are sums over three matched sequences, including route-specific construction and failed submissions. Totals use unrounded times. All 81 session targets including controls passed independent rechecking. Portable took 35.4 seconds longer than direct and saved 19.0 seconds against families. It beat families in two of three blocks. The bounded tasks and supplied decomposition made reuse easy in every arm. A maintainer could batch independent branches, so the elapsed times cannot price each edit separately.

[Elaborated dependencies](proofs/data/audit/dependencies.csv) establish actual reuse. [Bindings](proofs/data/audit/bindings.csv) connect the targets to the same frozen workers for each route. All nine maintainers identified the invalidated assumptions before submitting. Selective maintenance checking used 6.14 CPU seconds, compared with 10.03 for clean replay and an additional 10.57 for dependency inspection. We saw no stale acceptance. The executable family specialisations covered the same local models. Changing proof route alone therefore delivered no runtime improvement.

### Which changes invalidated which claims?

The fixed compaction baseline was conditional Rust. The bitmap baseline was a direct scan. Ratios below use warmed whole calls, including construction and dispatch, paired by seed and placement. Worst means the largest median ratio over four classes at two placements. The competitive limit was 1.05.

| Independent change | What survived | What had to change and the measured result |
| --- | --- | --- |
| Odd to even selection | Prefix order, modular composition and generic row reasoning | Recheck mask, summands and tail. Packed even reached 0.783 worst against even scalar |
| Byte to dword indices | The same permutation theorem for all 16 masks | Recheck address, decoding and consumption. The table grew from 128 to 512 bytes for a 0.995 paired time ratio across the mix. Keep bytes |
| No writes beyond the final count | Committed prefix and capacity facts | Full-width stores faulted at the protected suffix. Masked stores passed but cost 2.219 worst against compliant scalar. Keep scalar for this objective |
| Many queries to five | Bitmap model and linked endpoint checks | Reassess the choice including per-call indexing. Worst index/scan rose from 1.000 to 1.825. Use scan on the small batches |
| Stack from 4 KiB to 256 bytes | Same mathematical claims and same binary | Recheck trusted cached bounds in 0.89 ms across 20 links. Two more objects failed. Regenerating bounds took 179 ms |
| Change compiler passes only | Source and abstract claims | Redo linked endpoint, resource and caller checks. Four builds passed ordinary output checks yet exceeded 4 KiB, including both new early-CSE-only cases |

The index was particularly useful for many long random queries, at about 0.016 of scan time. Many short queries were close. The five-query experiment includes three boundary probes and gives no general crossover threshold. The [bitmap proof](proofs/models/Bitmap.lean) establishes construction from arbitrary initial scratch, endpoint arithmetic and ordered answers. The [linked endpoint checks](native/endpoint.py) assume the right state at loop entry. Actual index construction and dispatch remain sampled. We used a local byte fill for the measured links because the external libc path defeated the stack analysis. Stack bounds depend on the stated addressing and ABI assumptions. Guarded executions independently confirmed the overages.

The compiler controls and bitmap changes were evaluator work. Only the compaction proof changes had replicated fresh maintainers. [Fixed class times](compact/data/classes.csv) · [Bitmap distributions](native/timing.csv) · [Resource and validation costs](native/costs.csv)

### Does access to evidence improve search?

All workflows started from ordinary optimised Rust. Compaction used an unconditional scalar starter here, unlike the conditional reference in the fixed study. Bitmap search started from an index. Ratios cannot be compared across the two studies. The [search registration](search/protocol.md) required a common abstract theorem, sampled Lean-derived examples on the linked function, an independent oracle, ABI probes and guarded stack executions. The evaluator selected one public nomination per deadline, then evaluated it on independent inputs at two placements. The tested-only and checked nominations coincided.

| Compaction workflow | Worst ratios at 50 s by block | Worst ratios at 105 s by block |
| --- | --- | --- |
| A · Rust | .446 / .449 / .441 | .417 / .478 / .430 |
| B · Plus compiler control, IR and assembly | .435 / .466 / .442 | .480 / .409 / .399 |
| C · Plus inherited evidence, already prepared | .429 / .407 / .441 | .391 / .388 / .412 |
| C · Charging 22 s preparation to each start | 1 / 1 / 1 | .391 / .388 / .412 |

All nine primary compaction sessions produced a faster Rust choice by 50 search seconds. At 105 seconds B beat A twice and C beat B twice. C reached first acceptance earlier than B in every block. Across three starts, charging preparation **once** brought time to first acceptance to 65.1 seconds for C versus 79.1 for B. Time to the first faster public edit came to 126.8 versus 126.9 seconds. A first proof could just cover the starter. On the single bitmap transfer, the corresponding long ratios were .919, .914 and .956 before preparation. Charging preparation left C with the starter. Small samples, placement effects and shared histories at the two deadlines limit interpretation.

**Which library the agents saw matters.** The matched searches ran alongside proof authoring, so C received adapted Experiment 27 lemmas and a mismatch decoder. The 22 seconds cover adaptation. Original development cost is unknown. We then [ran three additional C sessions](search/supplement/report.md) with the new E1 contract and lemmas. Charging 35.81 seconds through cold acceptance and 36 seconds to package and check them left 33.19 seconds to search by the long deadline. The scores were 1, .466 and .444. With the library already available the same sessions scored .422, .433 and .390 at 105 seconds.

All three used the simple induction lemma `direct_filter_eq`. None needed `block_step` for the search theorem. Replaying with just the induction lemma succeeded and removing it broke their proofs. The full preparation cost exceeded the observed savings even when shared over three starts. We lack a separate price for just the lemma. This later wave used fresh reserve seeds and had no concurrent control.

**Compiler and representation decisions.** No custom pass sequence won a primary nomination. All 219 distinct Rust submissions in the primary study and continuations passed ordinary optimised replay. Three compaction finalists used assembly. In one paired 55-second continuation from the same Rust worker, assembly reached .376 worst against .471 for further Rust and .429 for their starting choice. Both authors changed more than the representation. Keep assembly available at this boundary. This one comparison cannot justify routinely maintaining two implementations. [Class times](search/data/classes.csv) · [Crossed builds and continuations](search/data/contrasts.csv) · [Costs](search/data/costs.csv)

## Where the evidence stops

* **Proved in Lean.** Local filter steps, ordered composition, modular sums, width bounds, and bitmap scan/index equivalence including the abstract scratch construction. The [E1 transfer](compact/Transfer.lean) discharges the step given a valid table. [Actual table bytes](compact/data/reserve_rows.csv) from the 46 packed search binaries reduced to two distinct tables. Both passed the same theorem.
* **Checked on particular code.** The [fixed block checker](compact/blocks.py) followed mask extraction, addressing, widening, permutation, stores, count and sum in the frozen loops under explicit register, instruction and entry assumptions. It failed to recognise the full block on all 46 packed search binaries and all nine independent earlier discoveries. A separately written assembly template brought the latter coverage to one of nine. These misses leave claims open. The static stack checker similarly covered eight of 62 distinct search binaries.
* **Sampled and trusted.** A compiled bad scalar tail passed the vector check and failed the oracle. Code with a swapped mask could retain a correct table. The protected suffix caught writes that ordinary output checking allowed. A certificate from the wrong build failed identity checking. We trust the recorded source and build chain, Lean and its axiom policy, decoding and local instruction interpretations, the test harness and caller premises. Neither a binary digest nor agreement on the sampled inputs proves the complete execution.

For the next study, hold the required local claim fixed across previously unseen lowerings. Start with the same two tables and vary how the code obtains the mask, advances the cursor and accumulates the sum. Compare the effort and false acceptances of adapting instruction templates with checking a short sequence of operations linked by register and memory dependencies. Include a faulty tail and a valid unfamiliar lowering. Count unknowns and charge checker construction before extending its scope.

## Reproduction and scope

The [fixed protocol](compact/protocol.md), [proof registration](proofs/registration.md), [native registration](native/register.md) and [search registration](search/protocol.md) retain their own budgets, controls and frozen inputs. Measurements used one Linux AMD Ryzen 7 255 host, System V x86-64-v3, rustc 1.99.1 and Lean 4.37.1. The component reports give pinned tools, sibling activity, variation, raw observations and replay commands. [Search replay](search/reproduce.md) separates archival checks from fresh inference. Run `python3 compare.py` here with Matplotlib to regenerate the chart.

Elapsed effort for each comparison includes failed work up to its stated checkpoint. Shared setup, evaluator audits and native measurements are recorded separately. Authors and machine workloads overlapped. Adding wall intervals across components would double-count work, including the E1 proof used again in the supplement. Inference usage is incomplete for interrupted sessions. We have no monetary cost estimate.
