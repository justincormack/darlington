# Experiment 33 — What does an explicit representation buy?

[Plan](../../experiment-33-predictable-lowering.md) · [Registration](registration.md) · [Reproduction](replay.md) · [Native results](native/README.md) · [Machine IR](machine/report.md) · [Correspondence](proof/report.md)

**Flat typed LLVM IR met the joint target on all three tasks and all 18 ordinary edits using the reduced pipeline. It took more work to write and change. It showed no clear verification advantage.** The two vector bases also met the speed target with just verification before the optimising backend. Both depended heavily on that backend.

The most useful distinction was between expressing a vector operation and eliminating its surrounding abstractions. Direct C primitives avoided the chains of Rust intrinsic calls. They still needed ordinary simplification of local storage. Rust with a short inlining and cleanup sequence produced competitive vector loops. Ordinary fully optimised Rust was a strong reference, including across edits.

**Keep an optimising backend and ordinary source.** Try deterministic expansion for named primitives and explicit loop-state descriptions where a demonstrated gap remains. Flat IR is a useful diagnostic and a candidate for generated output. These results give little reason to make manually maintained IR or Machine IR the default.

## Comparison

We used three disjoint [reserved lineages](../32-vector-semantics/reserve.md) on the same AMD Ryzen 7 255. Each primary implementation came from a fresh session with a common operation-level strategy. No author saw the other implementations or timing feedback. Two additional independent blocks tested construction sensitivity. Only the first block received the reserved edits. See [all maintained sources](src/), [exact task packets](author.py) and [author records](data/authors/).

| Task | Matching choices and entry state | Implementation contract |
|---|---|---|
| B · bitmap | For each query start at floor(lo/64), count four complete words per group with two half-local nibble shuffles, byte addition and SAD against zero. Four qword sums. | Handle remaining words, subtract excluded low bits and add final bits. No scratch or index. At most 8,192 words and queries. |
| C · stable compaction | Start at zero. Four qwords, sign mask from bit zero, 16 rows of eight byte indices widened to dwords, permutation, full store, count and selected modular sum. | n output slots for up to 131,072 words. Preserve the committed odd prefix. A store can extend beyond it within capacity. Scalar conditional tail. |
| T · adjacent differences | Carry word zero when present, then consume one new word per step. Hold previous word and running sum across the internal noinline XOR-popcount call. | Zero on n below two. Return the sum over all adjacent pairs, n up to 131,072. No writes to caller data. |

Following Experiment 32, the packet requested the actual phase, memory extent, accumulated meaning and exit state. Private spills were allowed within the 4 KiB stack budget. Reviewers used actual recurring cuts. No one had to invent a multiple-of-width prefix for the entire input. All tasks used the same natural alignment, disjoint buffers and Linux x86-64-v3 System V caller. See [the native checks](native/protocol.md) and [mathematical targets](proof/protocol.md).

* **H** used ordinary Rust 1.99.1 with intrinsics. The reference throughout the edits was that task's original directly compiled rustc O3. Direct edited Rust was a separate diagnostic.
* **E** used named C macros, Clang vector types, builtins and static expansion. The [public pilot](data/pilot.txt) showed zero non-intrinsic calls on first emission versus 20 in Rust. Clang emitted four allocas, removed by minimal cleanup. We stopped before building a custom generator. Clang 19 and rustc use different frontends. The comparison includes those differences, particularly aggregate handling, attributes and function order.
* **I** was independently written typed LLVM IR with explicit SSA loops. No compiler-generated Rust or C IR was supplied. The nine primary programs took 180 s maximum each including local checks. Files froze before evaluation builds. Times include launch and service waits.

For H and E we disabled the normal frontend optimisation pipeline before standalone replay. Rust's LLVM 23.1.1 tools verified and lowered all three representations with matching target and layout. The flat inputs specified the triple, and opt supplied the same data layout observed on H/E. Minimal **M** runs always-inline, SROA, instcombine and simplifycfg. Reduced **R** adds CGSCC inlining, another cleanup and global DCE. Full **F** uses default O3. A suffix 3 or 0 selects llc O3 or O0 on that pipeline's bitcode. Neither M nor O0 means zero compiler work. **R3 was fixed for every primary comparison** before opening new cases.

## Predictability under ordinary edits

Each of six [single edits](edits.txt) started independently from its base. Authors extracted a helper, named an intermediate, grouped temporaries, reordered independent work, introduced a static parameter and moved a constant across a helper boundary. Flat IR used the nearest equivalent, including SSA renaming, insert/extract and alwaysinline helpers. We counted all six as applicable. A separate two-accumulator change tests strategy stress.

A build had to pass both native placements and the [structural checks](analyse.py). We required the designated vector operations and full C store or T call, no residual aggregate alloca at R, and no out-of-line B/C helper. We counted tail transfers too. The specialised policy must disappear, with fixed external ABI and no new runtime selector. Inspection of the maintained edits and linked roles complements the automatic instruction and record filters. An operation count cannot establish correct operands or memory safety.

The runtime limit is 1.05× the same task's fixed Rust base, in **every** class at **both** placements. At least four of five independent seed medians must pass per cell. Four slower seeds give a slow verdict, other splits remain unresolved. A lineage needs its base and **all** applicable edits to pass without repair. Each entry below covers six edits, excluding the base. Worst includes the base and gives the highest class-placement median. [Full scores](data/edits.csv) · [Per-cell results](native/derivatives/cells.csv)

| Task | Source | Base structure / speed | Structure | Speed | Joint | Unresolved speed | Distinct binaries incl. base¹ | Worst | Qualified |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| B | H | yes / yes | 6 | 1 | 1 | 5 | 1 | 1.0504 | no |
| B | E | no / slow | 0 | 0 | 0 | 0 | 2 | 2.573 | no |
| B | I | yes / yes | 6 | 6 | 6 | 0 | 2 | 1.047 | **yes** |
| C | H | yes / yes | 6 | 4 | 4 | 2 | 2 | 1.0503 | no |
| C | E | no / yes | 0 | 4 | 0 | 2 | 1 | 0.980 | no |
| C | I | yes / yes | 6 | 6 | 6 | 0 | 1 | 0.997 | **yes** |
| T | H | yes / slow | 6 | 0 | 0 | 0 | 2 | 1.197 | no |
| T | E | yes / yes | 6 | 6 | 6 | 0 | 1 | 1.021 | **yes** |
| T | I | yes / yes | 6 | 6 | 6 | 0 | 2 | 1.002 | **yes** |

¹ Full shared-object hash at placement 0. Both placements were checked independently. The 54 edit attempts produced few different implementations. All 54 passed the native checks. All also retained the expected operations and eliminated aggregate storage. The failures of E's structural test were helper boundaries.

**The headline qualification gap overstates the difference in stability.** Every B-H edit emitted exactly the same shared object at placement 0, yet five timing comparisons were unresolved. Identical controls can straddle the cutoff. In the ordinary edited rustc runs 17 of 18 passed and the remaining compaction reorder was unresolved despite being byte-identical to its reference. [Paired comparisons with the edited Rust source](native/edited.csv) preserve that second baseline. We did not tune, rerun or drop a close cell to cross the threshold. The [18 further base implementations](data/replicas.csv) reproduced the nine original binary-level pass/fail combinations for structure and speed twice, including the E helper issue. They do not replicate the edit series.

### An authoring confound

The C packet said to use a named macro in the required noinline scalar helper. That requirement was intended for T. All three sets of C authors also retained out-of-line scalar code in B and C. The B/C strategies only needed the vector primitive and a scalar tail. This ambiguity undermines any claim that C intrinsically requires those calls. We kept the first results and [forced only those helpers inline](cohorts.py) in separate, unscored builds of the bases and six preserving edits each.

That repaired all 14 structural failures. For the scan, R3's worst ratio fell from 2.559 to 1.307 on short queries. Only the repaired F3 base passed, at 0.998. For compaction the repaired R3 base and five edits passed, with one unresolved. E could express both choices without another language feature. It did not reliably match flat IR's measured result on these edits.

## What work remained?

Worst median ratio to the fixed Rust reference, by representation, pipeline and backend. R3 text is linked .text bytes, including helpers. Other sizes, exact inputs, allocations, instruction counts, whole-file identities and failures are in the [matrix](data/matrix.csv) and [per-build records](data/build/).

| Task/source | M3 | R3 | F3 | M0 | R0 | F0 | R3 text B |
|---|---:|---:|---:|---:|---:|---:|---:|
| B H | timeout | 1.049 | 1.002 | timeout | 9.442 | 4.989 | 279 |
| B E | 2.552 | 2.559 | 2.405 | 9.535 | 9.498 | 5.213 | 382 |
| B I | 1.045 | 1.041 | 1.040 | 5.152 | 5.157 | 5.177 | 306 |
| C H | 99.50 | 0.995 | 1.024 | 174.8 | 7.438 | 2.519 | 165 |
| C E | 0.980 | 0.977 | 1.095 | 7.985 | 7.992 | 4.469 | 194 |
| C I | 0.994 | 0.996 | 1.017 | 4.286 | 4.295 | 2.512 | 174 |
| T H | 1.197 | 1.197 | 1.000 | 1.802 | 1.802 | 1.600 | 108 |
| T E | 1.020 | 1.020 | 1.196 | 1.801 | 1.801 | 1.600 | 105 |
| T I | 1.000 | 1.000 | 1.000 | 1.602 | 1.601 | 1.600 | 103 |

* **Reference replay.** H F3 reproduced both directly compiled rustc links byte for byte on all three tasks. The full pipeline was free to change the loop. B H grew from two to twelve static shuffles and from 279 to 774 text bytes. C H grew from one to three permutations and 165 to 510 bytes. We did not charge those extra copies as source decisions.
* **Expansion and normalisation.** M left 41 and 37 linked calls in the H scan and compaction. R left none. The two scans that exceeded the ten-second admission budget passed the same [longer checks](data/long-guard.csv). [Diagnostic timing](diagnostic/results.csv) found M3 up to 103× and M0 252× slower on five-query batches. They remain first-pass misses. Inlining without the two cleanup sweeps removed the calls in both H vector workers but left 102 and 85 allocas and worst ratios of 4.64 and 4.27. Verification alone or a cleanup sweep alone left unresolved memcpy references at link. Every failure remains in the matrix.
* **Direct operations.** E emitted 23 and 22 allocas in B/C. A single cleanup removed them. Verification alone gave worst ratios of 4.81 and 4.21. Flat B and C started with no calls outside LLVM intrinsics and no allocas. With only verification and the normal backend their respective worst ratios were 1.042 and 1.012, both passes. These [ablations](native/maintenance/results.csv) isolate bundles. They cannot assign the entire effect to one pass.
* **Backend.** No O0 backend base qualified. R0 on flat IR introduced 25, 16 and 9 spill slots versus zero at R3. [Machine records](data/frames.csv) distinguish spill annotations and stack frames from IR storage. The largest frame statistic is per function, not a proof of stack use across calls. Guarded stacks were tested separately. With the R input fixed, the basic allocator still passed six of nine runtime comparisons, including all three I workers. Scheduling, coalescing and placement also change with backend effort.

### The helper placement reversal

At R3, the T-H and T-E inner loops agreed except for the relative location of their helpers. H failed and E passed. At F3 their rankings reversed. We rebuilt **all six** H/E/I × R3/F3 inputs using function sections and linked each with work before or after the helper. [The comparison](layout.py) requires identical decoded instructions in each function after relocating internal branches and the one helper call. Both original placements and both orders were tested with the same five-seed protocol.

| Inputs | Work first, worst | Helper first, worst |
|---|---:|---:|
| H R3, E R3 | 1.021 pass | 1.197 slow |
| H F3, E F3, I R3, I F3 | 1.196 slow | 1.000–1.001 pass |

[Every verdict reversed](layout/results.csv). Moving the entire text by 32 bytes did not cover this source of variation. The result supports an interaction between relative placement and loop shape. It does not identify a microarchitectural cause, and there was no search for a favourable address. The original forced-helper transfer target measures a real boundary cost. The [scalar assembly control](native/primary/results.csv) without that requirement took at most 0.466× the T reference. The scalar B and C controls and the scalar assembly compactor all missed their respective vector targets.

### Machine IR

[The separate pilot](machine/report.md) captured a public scan at two points. Restart after virtual register rewriting reproduced the object. Restart before greedy allocation shortened text by 19 bytes and one timing cell was unresolved. An edit at the physical checkpoint changed two bytes and passed all eight timing cells. This illustrates why an unchanged restart belongs in each comparison.

A new virtual-register T worker passed independent samples and its physical restart matched. It initially reloaded both inputs per pair. A separate repair held the previous word as required. Both missed the runtime target, at 1.196 and 1.194 worst. Author effort was about 39 s plus 17 s for repair, on top of 44 s inspection and 10 s editing in a single session with access to public scaffolding. This pilot does not support an independent ranking of MIR author productivity.

## Did explicit code lower the cost of correspondence?

**We found no consistent saving.** On the nine primary R3 programs, fresh authors used either the executable alone or the same executable plus the pre-allocation definitions. A third condition on B added a mechanically checked shuffle equation. The same masked reviewer judged the competing answers for each program. The [correspondence report](proof/report.md) gives the actual cuts, oracle, links, role maps, independent reviews, faults and trust assumptions.

| Evidence given | Reviewed groups | Total author s |
|---|---:|---:|
| Linked code alone | 9/9 | 755 |
| Plus virtual definitions | 9/9 | 761 |
| B only, linked code alone | 3/3 | 261 |
| B only, plus definitions | 3/3 | 247 |
| B only, plus definitions and checked operation | 3/3 | 298 |

There was one session per cell, including two checked submissions saved before the launcher killed the process. All nine whole-function arguments in the recovered cohort received independent acceptance, with T covered in the group sessions and B/C taking a further 637 s. These are reviewed machine arguments. Lean establishes selected expressions and tables. It does not prove the linked functions. Review took 818 summed seconds across the nine joint sessions. Neither group review savings nor equality of assurance beyond the audited scope follows from these totals.

* **Automatic transfer.** The frozen Experiment 32 projector rejected all six B links over an unused Lean binder warning. Reapplying the historical rename after scoring recovered all six sets of lane equations. A common symbolic diagnostic then checked cursor updates, loads and branches under the physical map. The six compaction links reused the earlier table theorem for all 16 rows each. Correct use of the row, store extent and scalar paths remained separate obligations.
* **One operation through lowering.** The [linked B-H certificate](machine/claim.json) follows the actual low-nibble shuffle. A source variable becomes a loaded SSA value and a selected virtual register. The index PHI becomes a mutable cursor before allocation. YMM4 subsequently holds three successive values. The constant changes from a full literal to a broadcast. The [trusted template checker](machine/certificate.py) reconnects these effects under the header and memory premises. It refused 15 corruptions and accepted two equivalent controls. Reusing a virtual register name could not establish that relationship by itself.
* **Freshness.** Nine warm packet comparisons took about 0.9 ms in total. All 90 altered inputs or bindings missed the cache. Three incorrect lane attempts separately exhausted Lean's heartbeat budget and remain unresolved refusals. A fresh challenge reviewer correctly classified seven invalid and four valid propositions. Cache misses show a binding changed. They do not prove the underlying code wrong.

## Costs and maintenance

Times are elapsed seconds from independent sessions including tool use, launch and waits. They are effort proxies. The [author ledger](data/author.csv) includes commands via the source archives, token counts and bytes. [Costs by lineage](data/costs.csv) keep inspection, building, authoring, review and checking separate. Do not add them to the concurrent critical path.

| Route | Three primary sources, bytes | Author s | Seven derivatives per task, s | Even change s | Cumulative implementation s | Reviewed base arguments s¹ | Joint reviews s² |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 5,051 | 132 | 275 | 25 | 432 | 480 | 282 |
| E | 5,348 | 139 | 284 | 26 | 449 | 450 | 279 |
| I | 9,525 | 168 | 392 | 30 | 589 | 463 | 256 |

¹ Executable-only groups and whole-function arguments, one case per task. ² Shared across evidence conditions. Extra author blocks took H/E/I 200/223/227 s and 122/120/164 s, showing considerable session variation. The measured cost of writing flat IR was concentrated in changing it. The six ordinary edits and one stress case were batched within one session per program, so per-edit author times are unavailable.

The [primitive probe](pilot.sh) used existing language mechanisms. There is no new generator cost. The public pilot and selection overlapped coordinator setup from 17:29 to 17:32 UTC. There is no isolated per-language setup charge. The common verification setup took about 192 s, so the partial cold costs for the recovered and preserved group studies are at least 947 and 953 s before review and application. The separate linked-operation diagnostic took about 209 elapsed seconds including inspection, development and controls. The inherited E32 model and documentation had already cost 454 s plus its 200 s public audit. Count those once when reconstructing the extended check from scratch. The broader historical toolchain cost, active human time and monetary inference costs are unknown.

### Changing the program and changing the allocation

* The [even-selection change](even.txt) preserved ordered row selection but changed which lanes were kept, their sum and the scalar predicate. All three passed the new native contract. R3 on I passed the new full Rust reference, H was unresolved and E slow. The sampled physical locations survived on all three, and all tables were rechecked.
* Switching from greedy to basic allocation on identical R bitcode moved at least one sampled role in **each** worker. Each change required rebinding. The extended B equations survived on H and I. E folded a memory mask and introduced different constant loads, exceeding that projector's vocabulary. The local shuffle theorem still applied. [All 24 changed links](proof/data/bindings.csv) passed sampled state checks. They did not receive fresh whole-function reviews. The cost of recovering that full assurance after change remains open.
* The two-accumulator strategy stress is outside the primary denominator. Rust compaction hit the pinned instcombine convergence check. A diagnostic allowance of three iterations instead of one built the same source and passed the guards but timing remained unresolved. Flat scan passed and flat compaction slowed. All three T stress workers passed. This was a strategy change and could alter layout as well as dependencies.

### Build latency

[Three shuffled fresh-process samples](data/compile.csv) per base and recipe used a new working directory with warm system caches. These are not cold OS boots. Each timed build reproduced its original link without pass tracing. The right column starts with a checked hash of the source and cached normalised bitcode, then reruns the backend and linker. It assumes the recipe and tools are unchanged.

| Task | Direct Rust ms | H R3 ms | E R3 ms | I R3 ms | Cached R3 range ms |
|---|---:|---:|---:|---:|---:|
| B | 42.2 | 53.7 | 43.4 | 25.1 | 12.9–14.2 |
| C | 39.9 | 54.4 | 43.8 | 23.1 | 11.4–13.2 |
| T | 26.0 | 37.3 | 42.2 | 20.8 | 10.4–11.0 |

Standalone H lost time to extra processes. Median version-only invocations were 10.5 ms for rustc, 17.7 for Clang, 3.7 for llvm-as, 4.4 for opt, 3.7 for llc and 1.3 for ld. These are startup diagnostics, not subtractions from the measurements. The compiler cost advantage of hand-written IR on these small workers was milliseconds per build. The observed additional implementation work was in seconds.

## Decision

The useful follow-up is to keep the same Rust caller and change only how a small set of named operations expands. Test whether the resulting early IR keeps the direct primitive, erases temporary storage and preserves the loop's entry and exit equations without relying on heuristic inlining. Run linked controls that change helper order separately from whole-text padding. Require the same reviewed claim before crediting saved verification effort.

This study supplies no evidence that persisting arbitrary lowered code improves maintenance. Preserve the readable choices, the small bit of state that cannot be cheaply recovered, and evidence tied to the exact executable. Regenerate the rest where the measured cost permits.
