# 28.5 | How much backend work survives explicit SIMD?

**Keep the optimising register allocation path.** With identical full LLVM bitcode, switching llc from O3 to O0 multiplied the scalar bitmap time by 1.85 and the explicit AVX2 time by 5.02. The interaction was 2.72, with the same direction in every class. A second, separately registered comparison recovered much of this cost by enabling the optimising allocation path at O0. Changing between two allocators within that path had much smaller effects.

## Scope and replay

This cohort answers the [backend question](../../../experiment-28-compiler-decomposition.md) independently of the larger middle-end search. See the [protocol](protocol.md) and [admission pilot](pilot.md). All four Rust workers use the Experiment 27 contract. The matched bitmap pair scans each range independently, with identical partial-word treatment and no index. The [explicit implementation](vector.rs) adds AVX2 nibble lookups and horizontal sums on complete groups of four words. The other pair tests memory traffic and control flow. Direct compaction branches on oddness. Packed compaction from compact-HD1 attempt 0 uses a permutation table and stores four words at the current output position. The position never exceeds the input cursor, which has four remaining elements on this path. Only the selected prefix is observable. This strategy change excludes it from the matched interaction.

Rust 1.99.1 emitted one x86-64-v3 codegen unit per worker with panic abort. A uses O3 with no prepopulated pipeline, retaining the residual pass dump headers. LLVM 23.1.1 from Rust applied the following pipelines to A with verification enabled.

* M runs always-inline and one sweep of SROA, instcombine and simplifycfg.
* R additionally runs CGSCC inline, another sweep and global DCE. Development IR showed retained helper boundaries. This is one preset across workers.
* F runs default O3. Its expanded replay and ordinary rustc-emitted optimised bitcode produced byte-identical objects to F through llc O3 in all four cases. Separately compiled rustc object references agreed on linked worker instructions and constant bytes at nominal placement. Packed's fingerprint also includes a differing read-only section name. All four reference mix ratios were within the equivalence band.

Each backend comparison checks the fixed input bitcode digest. The 96 cells cross four workers, three pipelines and eight backend settings. Including references, restarts and complete assembly gives 120 routes and 80 distinct nominal linked graph fingerprints. All passed. Each new object went through guard, ABI, alternate 4 KiB stack, supplementary boundary and oracle checks. Timed processes also checked outputs. These establish sampled behaviour only. Stack guards test exercised paths and the frame sizes below exclude nested calls.

## Fixed input comparisons

Warm microseconds per request and paired time ratios on an AMD Ryzen 7 255. The mix gives each of four classes equal weight in log time. Absolute times combine the two placement medians geometrically. Ratios are paired before aggregation, so division of rounded times need not reproduce them.

| Worker | M O3 | R O3 | F O3 | F O0 | M/F at O3 | R/F at O3 | O0/O3 on F |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 15.11 | 15.11 | 10.84 | 61.82 | 1.383 | 1.383 | 5.692 |
| Packed | 312.90 | 5.09 | 5.52 | 21.43 | 56.651 | 0.928 | 3.853 |
| Scan | 70.42 | 48.04 | 35.82 | 66.13 | 1.978 | 1.346 | 1.848 |
| AVX2 | 2517.01 | 31.75 | 33.17 | 166.90 | 76.136 | 0.960 | 5.021 |

No M qualified. R qualified on all classes for AVX2 and packed. Full optimisation hurt packed on three classes and AVX2 on short queries (R/F 0.906). The AVX2 mix direction remains unresolved under the stricter two-sided rule. Direct lost on sparse, dense and clustered inputs under R.

| AVX2 penalty divided by scan penalty | Mix | Interpretation |
|---|---:|---|
| M/F at O3 | 38.704 | Complementarity |
| R/F at O3 | 0.715 | Substitution |
| O0/O3 on M | 0.751 | Unresolved across placements |
| O0/O3 on R | 1.897 | Complementarity |
| O0/O3 on F | 2.717 | Complementarity |

**Enabling normalisation** matters even for intrinsics. M AVX2 has 24 LLVM definitions and 36 static calls in the linked graph. Packed has 17 and 24. R leaves one function and zero calls in both. R AVX2 retains two vpshufb instructions where R scan has none. F produces 12 and 10 respectively. The explicit decision can replace some vectorisation once helpers disappear. Expanding it further offers little here. R AVX2 occupies 306 reachable code bytes against F's 763, packed 181 against 358. The experiment measures a bundle of inline and cleanup passes.

**Optional refinement** mattered selectively. Disabling block placement on F direct changed branch polarity and fall-through around stores, costing 1.301× overall and 1.59× on sparse inputs. Short bitmap queries cost around 1.26× on both implementations. Requesting FastISel produced fallback messages on every F worker. This mixed selection cost 1.173× on direct. Suppressing the machine scheduler, peephole or copy propagation generally had smaller mix effects. Direct reproduced the exact executable with either scheduler or copy propagation disabled. Pass argument listings alone cannot establish that a scheduled pass changed code.

## Allocation and machine state

[Checkpoint measurements](data/machine.csv) count static MIR instructions including pseudos. Columns run from finalised selection through just before greedy, just after virtual register rewriting and after prologue/epilogue insertion on F O3. Last columns show F O0 for comparison.

| Worker | Selected | Virtual | Physical | Frame stage | COPY before → after | Frame bytes O3 → O0 | O0 spill slots | O0 tagged loads / stores |
|---|---:|---:|---:|---:|---|---|---:|---|
| Direct | 99 | 73 | 69 | 69 | 6 → 2 | 0 → 272 | 50 | 63 / 75 |
| Packed | 134 | 97 | 93 | 93 | 9 → 5 | 0 → 392 | 56 | 77 / 84 |
| Scan | 205 | 157 | 153 | 190 | 10 → 6 | 48 → 392 | 49 | 63 / 70 |
| AVX2 | 240 | 186 | 182 | 219 | 15 → 11 | 48 → 536 | 58 | 76 / 84 |

O3 has zero tagged spill slots. Access counts use spill-slot annotations and give no dynamic counts. Before greedy there are 14, 29, 89 and 105 referenced virtual IDs respectively. The archived maximum span measures textual distance only. For example direct's length arrives in RSI, survives the entry test on the nonempty edge and overlaps the low-bit remainder in R8D before the main loop. Its virtual class requires a byte subregister. Index operands exclude the stack pointer. Flag dependencies constrain compare and branch placement. AVX2 also uses 128- and 256-bit vector classes and the scheduler reorders operations before allocation. Basic allocation retained the selected opcode sequences, though physical COPY counts rose to 10 and 14 in scan and AVX2. Mix ratios on F ranged from 0.995 to 1.022.

The [follow-up](diagnostic.md) used 200 fresh process runs on identical F inputs. [Paired ratios](data/paths.csv) below use contemporaneous normal O3 as denominator.

| Worker | O0 | O0 optimising allocation | O3 fast allocation |
|---|---:|---:|---:|
| Direct | 5.590 | 1.529 | 5.320 |
| Packed | 3.705 | 1.016 | 4.041 |
| Scan | 1.853 | 1.128 | 1.818 |
| AVX2 | 4.921 | 1.357 | 4.794 |

All four improved materially at O0 with `-optimize-regalloc=true`. AVX2's frame fell from 536 to 48 bytes and tagged accesses from 76/84 to 3/2. The reverse control at O3 gave 584 bytes and 92/83. Disabling fast selection alone at O0 gave 0.934–0.991× O0. Switching away from regallocfast also brings in live intervals, coalescing, machine scheduling, greedy allocation, virtual rewriting and machine copy propagation. Attribution to greedy alone remains unsupported.

## Serialisation and edits

Restarting before greedy reproduced three objects. AVX2 changed from 763 to 744 bytes with equivalent timing (1.003× mix). The cause of the changed allocation or encoding remains open. Restarting after virtregrewriter reproduced all four objects. Running machine-cp alone on physical direct before restart also reproduced its object.

Both edited direct variants replace six INC64r operations with ADD64ri8 of one. All have dead flags so the different carry behaviour is unobservable. Virtual operands retain LLVM allocation. The physical edit additionally renames the R9 family to unused caller-saved R11 including live-ins throughout this call-free leaf. Neither holds a SysV argument here. RDI, RSI and RDX carry input, length and output. RAX and RDX return count and wrapping sum. Memory references, control flow, stack and callee saves are unchanged. LLVM verified both and late lowering preserved the edits. Both reached 244 bytes against 234. Virtual and physical times were 11.50 and 11.24 µs, ratios 1.056 and 1.032 with unresolved direction. The complete four-way assembly control took 13.50 µs at 158 bytes, 1.246× direct F. Retain source and diagnostic recipes. No edit warrants ongoing MIR maintenance.

## Evidence and reproduction

[Linked results](data/linked.csv) include first calls, class times, sizes and executable identities. Class indices 0–3 mean mixed, sparse, dense and clustered for compact and random, short, aligned and repeated for bitmap. [Ratios](data/ratios.csv) include both verified entry placements. Five seeds each run seven rounds per class. Four of five paired observations at each placement must support the same side or interior of the reciprocal 5% band. Qualification uses its upper bound per class. Placement matters particularly on scan M/F (1.53 and 2.55). Sibling ticks occurred in 30 of 830 primary process runs. Excluding affected pairs moved the first table's mix ratios by under 0.2%.

From this directory, regenerate tables from the archives with `python3 summaries.py` and `python3 paths.py`. These checks need only Python on Linux and the repository, with no compiler or affinity setup. The compressed JSON includes tool commands, pass traces, disassembly, checkpoint data, hashes, order and samples. To replace the archives in a separate checkout with the same CPU numbering, Rust LLVM tools, GNU tools and Python 3.13, run

```sh
python3 backend.py pilot
python3 backend.py build
python3 machine.py
python3 timing.py register
python3 timing.py measure
python3 summaries.py
python3 paths.py collect
```

One agent spent about 15 minutes including analysis and reporting. The pilot finished after about three minutes. Main builds took about 108 s including 104.65 s for checking and linking. Recorded rustc, opt and llc subprocesses there totalled 0.44, 0.35 and 1.36 s respectively, excluding the separate MIR study. Primary timing took 79.13 s wall and 77.76 s child CPU. The diagnostic took another 11.64 s including builds. A final archive portability check regenerated the CSV files byte for byte and repeated the six direct pilot routes twice (about 7 s), matching linked identities. Inference billing data was unavailable. These costs do not establish a practical compilation saving.
