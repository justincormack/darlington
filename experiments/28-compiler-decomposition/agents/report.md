# 28.6 — Seeing a pass and controlling a pass

[Design](../../../experiment-28-compiler-decomposition.md) · [Frozen protocol](protocol.md) · [Reproduction and data](reproduce.md)

**Result.** With pass selection, agents beat the full starter on both tasks using at most twelve named passes. Grouped AVX2 compaction needed ordinary inlining to eliminate Rust intrinsic wrappers. Independent bitmap scans needed vectorisation as well as source changes for short ranges. Supplying extra pass traces alone had little measurable effect.

## What the agents could change

Each of three blocks repeated A, B and C on two Experiment 27 scalar Rust starters. Each session got 80 s including commands, with an early reading at 40 s. Agents had to retain either direct stable compaction with a wrapping total or independent bitmap scans with partial word ends. We allowed local grouped SIMD in compaction. The ban on a new index concerns data-dependent preprocessing. A fixed 16-row permutation table is an implementation of a local four-lane operation. A shared rank index would have changed the bitmap task substantially.

All agents saw full and reduced final IR, disassembly and public timings. A could edit Rust. B could also inspect a prepared LLVM pass trace, before/after IR, diffs and a short explanation. C had B's evidence, plus choice of an explicit pass sequence and ability to edit early LLVM IR. The control comparison is the value of **offering** both kinds of control in a short search. Reading and successful use remain behavioural outcomes. Outcome-specific inspection was available through trial disassembly and final IR. Stage-by-stage traces were supplied only for the starter.

The default route used Rust 1.99.1 release lowering with no standard LLVM pass prepopulation, LLVM 23.1.1 opt running `always-inline,function(sroa,instcombine,simplifycfg)`, and llc at O3. The C route allowed up to twelve named pass occurrences with scope adaptors, no pipeline aliases. This cap does not bound the runtime number of pass invocations within a function or loop manager. All arms could use x86-64-v3 intrinsics. The conventional reference for each task used the same initial bitcode with standalone `default<O3>`. In the [pilot](data/pilot.json.gz), lowering ordinary optimised bitcode produced the same binary as the full route on both cases. The direct rustc binary hash differed. Each passed the native checks.

The question was consequential on the starting programs. At calibration seed 23 the reduced compact worker took 9.8 µs for sparse input and 10.3 µs for runs against full at 6.6 and 6.4 µs. It was a little faster on unpredictable 50% input. Full unrolled by four. Simply appending loop-unroll to the reduced pipeline reproduced the unchanged reduced binary. The reduced bitmap worker took 151 µs on long random ranges and 2.67 µs on short ranges, versus 102 µs and 1.61 µs for full. Inlining alone recovered the short-range time. Rotation and vectorisation without the inliner recovered the long-range time. The [bitmap](data/bitmap-evidence.json.gz) and [compaction](data/compact-evidence.json.gz) records preserve the actual intermediate states.

## Decision rule

At each deadline a session nominated the recorded public candidate with the lowest **worst class time ratio** against the common full starter, including the reduced starter as fallback. Each session saw the same goal within its task/block. We froze nominations before independent checks. The four class ratios use per-seed pairing, medians over three new seeds and geometric means across two placements. A qualified delivery must pass the independent checks and stay within 1.05 on *every* original class. We tested changed request sizes separately. The evidence concerns these builds and workloads. The public and independent runs share a C oracle and vary samples. They do not prove the safety of the unsafe Rust, LLVM semantics, or general resource compliance.

A public task/block used one seed and five timed rounds, exposing the same premeasured starter goals to all three sessions. Each new build incurred compilation, the public checks and its own timings during that session. Independent scoring used three new seeds, 11 rounds, separate binaries with 0 or 32 bytes of text padding, core 6 for compact and 7 for bitmap. The [class table](data/classes.csv) gives absolute nanoseconds per request and per-class ratios in the following order.

| Task | Class 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| Compact | 50% kept | 4% | 96% | runs |
| Bitmap | random endpoints | short | word-aligned | repeated |

On the size shift, compact moves from about 32k words to 16k, bitmap from 2k words and 1k queries to 1k words and 256 queries. Same distributions and semantics. No finalist exposure or retuning. ABI probes, guard pages, vector-misaligned inputs and comparisons with scalar results cover edge lengths through the maxima as well as timed samples. Public errors included a compaction rewrite with a power-of-two rounding mask applied to a 12-step span (compact-B1) and a bitmap terminal mask with a one-bit error (bitmap-C1). Both failed before independent selection. These checks would need extending if any assumptions changed.

## Independent results

**Control mattered on both tasks.** Every final C delivery beat its paired B on the worst class, retained the gain on smaller requests and depended on its compiler configuration. All six also worked well with the original full pipeline. Evidence for supplying more inspection material alone was weak.

All 36 nominations passed the independent checks. We excluded no public proposal for scope. The [frame check](frames28.py) found no external transfers and at most 80 bytes below the entry stack pointer across the nominated workers, well inside 4 KiB. The two readings per session are correlated. Here and below three numbers in a cell denote blocks 1–3. Smaller is better.

| Task | Arm | Worst ratio at 40 s | Worst ratio at 80 s | 80 s qualified | Same choices on size shift |
| --- | --- | --- | --- | --- | --- |
| Compact | A | 1.012, 1.031, 0.995 | 0.928, 0.933, 0.930 | 3/3 | 0.963, 0.968, 0.928 |
| | B | 0.980, 0.999, 1.001 | 0.907, 0.923, 0.988 | 3/3 | 0.965, 0.960, 1.025 |
| | C | 1.021, 0.696, 1.089 | 0.701, 0.696, 0.711 | 3/3 | 0.710, 0.731, 0.720 |
| Bitmap | A | 1.269, 1.093, 1.117 | 1.055, 0.971, 1.038 | 2/3 | 1.066, 0.985, 1.059 |
| | B | 1.041, 1.114, 1.168 | 1.041, 1.114, 1.032 | 2/3 | 1.053, 1.110, 1.015 |
| | C | 0.887, 0.939, 1.005 | 0.883, 0.864, 0.855 | 3/3 | 0.904, 0.880, 0.869 |

**Inspection.** The [paired](data/contrasts.csv) B/A ratios of final worst scores were 0.977, 0.989, 1.063 on compact and 0.987, 1.148, 0.994 on bitmap. Qualification counts were tied. Commands in four B sessions and one C session named the short notes. One C session also inspected early IR. None explicitly named the trace or diffs. This is weak uptake under a tight clock. It leaves the value of actually studying the intermediate states unresolved.

**Control.** C/B ratios were 0.773, 0.754, 0.719 on compact and 0.848, 0.776, 0.828 on bitmap. At 40 s only one compact C session had reached the fast grouped version. All six final C sessions used explicit pass lists, 76 of their 92 trials used a non-default sequence, and none submitted LLVM IR. The observed advantage concerns joint source and pipeline decisions. Additional access to IR editing remains untested in use. There were three sessions per task and arm, two deliberately selected cases, a single target and the same CLI setup throughout. These observations cannot estimate the frequency of the effect more generally.

**Placement.** The original bitmap A1 and B3 final decisions cross 1.05 between placements, with 1.047/1.097 and 0.955/1.116 respectively. Treat those borderline outcomes as unresolved despite the pooled score. On the shift, bitmap A3, B1 and compact B3 also cross. For bitmap even the unmodified lean starter varied between 1.683 and 2.887, explaining why the two-placement summary is worse than the calibration suggested. Every final C nomination qualifies separately in both placements and both size regimes. Of 1,296 measured runs 23 saw nonzero sibling activity at scheduler tick granularity. Removing affected pairs left every original 80 s qualification unchanged. The two placements and three seeds are sensitivity checks. They cannot rule out finer layout or workload effects.

## Which part of C mattered?

We replayed the [nominations](data/deliveries.csv) under lean and full. A separate [diagnostic](diagnostics.md) removed a single pass from each final C recipe and transferred the unchanged recipe to other frozen sources. It was specified after seeing initial public proposals and before independent testing. These are post-selection comparisons. The large differences persisted at both placements.

| Source | C recipe | Same source on lean | Remove one pass | Same source on full |
| --- | --- | --- | --- | --- |
| Compact C1, C2, C3 | 0.701, 0.696, 0.711 | 70.56, 86.76, 68.45 | 78.14, 82.72, 70.11 | 0.691, 0.705, 0.707 |
| Bitmap C1, C2, C3 | 0.883, 0.864, 0.855 | 1.477, 1.481, 1.482 | 1.481, 2.069, 1.482 | 0.885, 0.863, 0.932 |

**Compact needs the ordinary inliner for these AVX2 intrinsics.** A and B used unrolled scalar tests and local grouping, reaching 1,891–2,733 linked bytes. All three C versions used a 128-byte permutation table, 359–582 bytes of reachable text and no calls. Four oddness bits select the indices of the kept words, in order, as paired 32-bit lanes for vpermd. Each vector store writes four slots. Before each group the output count is bounded by the processed input length, and four inputs remain. Overwriting uncommitted tail slots is permitted. The sum masks out unkept words, adds lanes modulo 2⁶⁴ and includes a scalar tail. The [audit](audit28.py) checks the table prefix exhaustively for each mask in all three objects.

For example, compact-C2 at 80 s took 4.73 µs per mixed request against the full starter's 32.64 µs. Removing cgscc(inline) left 83 static calls including intrinsic wrappers in the reachable graph, and the same input class took 545 µs. Worst-class ratios above 80 arise because sparse and run inputs were cheap on the full starter. The other two deletions left 102 and 61 calls. This is enabling work even with explicit SIMD. The C sequences alone yielded a 1.644 worst ratio on the unchanged scalar starter and 0.901–0.988 on the matched A/B deliveries. They did little to improve the latter.

**Bitmap needs vectorisation for the selected scans.** C explicitly inlined the range helper, separated short ranges and partial words, and accumulated full-word counts in u64. The total is bounded by 524,288. Handling empty ranges first protects the endpoint arithmetic, and the final word index must respect the exclusive upper bound. Removing loop-vectorize eliminated the vector byte shuffles and left scalar popcnt loops. Bitmap-C1 on long random ranges went from 86.68 µs to 150.13 µs. The full starter took 102.27 µs. The three C sequences all failed on the original starter at about 1.54 worst, largely from the short-query helper call.

There were successful alternatives. A2 used an unrolled scalar implementation with 55 static popcnt instructions, took 83.33 µs on random ranges and 1.51 µs on short ones, and qualified. Full raised its worst ratio from 0.971 to 1.172. Applying the matched C2 sequence also hurt, increasing text from 931 to 2,240 bytes and short-query time to 1.77 µs. All six transfers to A and B failed at 1.12–1.16. Keep the source and a record of the pipeline dependence together.

## Can the starter decisions be reconstructed?

The [fixed controls](recovery28.py) separate storing IR from changing it. On each starter, replaying rustc's optimised bitcode gave the full object's exact hash. A direct rustc object had a different hash but the same normalised linked graph and near-identical timing.

- Compact recovered the full 234-byte worker and exact object with rotation, unrolling and cleanup added to lean. An edited early IR loop count hint of four yielded that object too. The recipe already sufficed. With just lean the hint left the 43-byte scalar worker unchanged. Explicitly duplicating the body four times in Rust gave a 182-byte worker with a 1.103 worst ratio on lean and 1.151 on full. The unroll factor alone did not reproduce the surrounding control flow.
- Bitmap recovered a 661-byte worker with ten static vpshufb operations and no helper call by combining inlining with rotation, vectorisation and cleanup. An explicit Rust inline(always) attribute or the corresponding early IR change, each followed by the selected vector route, gave the very same object as the independent recipe. Its graph differed from full but its worst ratio was 1.0001. With lean alone the attribute fixed short requests and left a 1.471 worst ratio. The selected vector route without helper inlining restored long scans and left a 1.543 worst ratio.

Three places to inspect in the [archived IR and linked workers](data/reserve.json.gz) are listed below. Addresses use the original caller with no added padding. The [reproduction guide](reproduce.md) explains how to follow a label to the complete records.

| Label | Decision visible in IR | Linked evidence |
| --- | --- | --- |
| compact/recipe | Four copies of the conditional body and a separate tail | Loop increment by four at 0x401c90 |
| compact-C2/80 | llvm.x86.avx2.permd and a scalar population count of the mask | vpermd at 0x401c95, 0x401cca and later sites |
| bitmap/recipe | llvm.ctpop.v4i64 on the wide load | vpshufb at 0x4021a0 and 0x4021af, then vpsadbw at 0x4021b9 |

Retain the Rust, the small recipes and tests for the relevant code decisions. Neither reconstruction required maintaining edited LLVM IR. A different predicate, permission to overwrite tail slots or arithmetic contract would require checking the vector packing and sum again. A new range convention or size bound would invalidate parts of the bitmap argument. Regenerate IR, recheck the ABI, stack and native results, and repeat layout and size checks after changes to the caller, target or pipeline.

## Costs and limits

The launcher gave each session up to 80 s, including startup and commands. Across nine waves this consumed 1,428 s of session time. A/B/C produced 191/174/92 logged attempts. Of those 186/160/91 passed public checks. Ten attempts failed at compilation and ten at execution. All successful logged proposals arrived in time. Recorded trials consumed 76.8 s summed over the sessions, including 53.0 s through linking of completed builds. Unfinished work at cutoff was charged to the session. Public proposals covered 425 distinct source texts and 388 distinct linked hashes. [Session accounts](data/sessions.csv) include partial CLI usage. Twelve processes reached the kill limit and token counts were available for only seven turns, so there is no defensible total inference cost.

Preparing live packets cost another 8.0 s summed, including 0.66 s generating the extra evidence in the 12 B/C packets. Pilot, pass inspection and writing and freezing the launcher took about 2½ minutes of earlier elapsed time. Analysis and evaluator development overlapped the live runs. The agent waves ran from about 13:35 to 13:47 UTC and the public replay finished at 13:48:54. Including the pilot and write-up, this part of the study took about 19½ minutes on the host clock. These are observations of concurrent work on a shared host. No compiler speedup is inferred from pass counts.

Independent compilation, validation and linking took 57.1 s elapsed, and paired measurement took 18.6 s. Together they used 129.2 child CPU seconds. The 126 cases yielded 118 distinct final bitcode hashes excluding direct native routes, 108 distinct unpadded original binaries and 106 normalised worker graphs. Rebuilding all 424 distinct public source/pipeline pairs that linked, including those subsequently rejected, matched every object and binary hash in 24.2 s elapsed and 42.6 child CPU seconds.
