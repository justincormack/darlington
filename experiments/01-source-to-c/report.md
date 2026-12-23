# Experiment 01 — Lean source to C

## 00. Establishing the measurement boundary

**Aim.** Can we vary just the C optimiser and still run a real Lean function through Lake's normal runtime and harness?

**Reproduce.** From the repository root run `python3 scripts/build.py` on Linux with the pinned Elan toolchain, Python 3 and GNU binutils. `lake build` alone builds the small list sum. The script creates an independent Lake tree, captures the actual compiler arguments and link response file, then regenerates C directly using Lake's module setup. See [recorded output](raw/smoke.txt) for paths, commands, hardware and versions. C, IR, Clang driver traces, objects and disassembly regenerate under `.lake/experiment/smoke/`.

**Results.** On logical CPU 4 of an AMD Ryzen 7 255, Lean 4.37.1 took 123 ms to elaborate the candidate and emit its artefacts. The C matched Lake's byte for byte. With bundled Clang 23.1.3 targeting generic x86-64, O1 and O3 took 41 and 43 ms to compile and 164 and 157 ms to link. The clean Lake build took 739 ms. These are single observations for sizing the experiment.

Lake selected O3, `-DNDEBUG` and `-DLEAN_EXPORTING`. The manual build keeps those defines and adds explicit `-fno-lto`. The assembly contains a traversal in `darlington_kernel`. The harness calls that symbol between two monotonic clock reads. Lake and both manual builds returned checksum 12757238777857 on 23 lists of length 256 including three warmups, with the same post-call input checksum.

**Conclusion.** We can isolate C compilation. Linking alone took several times as long, so a cheaper C compile might have a small effect on rebuilds. Measure the stages independently. Use the same exported, owning interface throughout to keep input disposal inside the call even for borrowed folds.

## 01. List fusion

**Aim.** Does Lean already combine filter, map and fold? Can an explicit accumulator meet release performance with a cheaper build? See [methods and data definitions](method.md), [predictions](NOTES.md), [timings and frontiers](Fusion/results.csv), [costs](Fusion/costs.csv) and [selection](Fusion/selection.csv).

**Results.** Both [implementations](../../Benchmarks/Fusion/) passed 264 differential cases, the two entry ownership probes and the [equivalence theorem](../../Proofs/Fusion.lean) for all lists of UInt64. Checking the test module including the theorem took 164 ms in one run. Times below are follow-up medians in microseconds per list. R and D denote reference and derived, and the suffix is the C optimisation level.

| Length | Ownership | Lake R | R1 | D1 | R3 | D3 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 256 | shared | 2.47 | 2.46 | 0.27 | 2.46 | 0.27 |
| 256 | unique | 3.03 | 3.05 | 1.42 | 3.03 | 1.42 |
| 4096 | shared | 42.68 | 42.62 | 4.32 | 42.58 | 4.31 |
| 4096 | unique | 62.16 | 61.58 | 25.47 | 61.40 | 25.54 |
| 32768 | shared | 337.65 | 338.05 | 30.23 | 336.86 | 30.92 |
| 32768 | unique | 426.79 | 425.39 | 191.60 | 425.09 | 191.29 |

The reference calls specialised filterTR, mapTR and foldl functions. Both construction loops test `!lean_is_exclusive`, can allocate on reuse failure and end with `List_reverse`. The derived IR has a single specialised fold. At O3 its inner loop uses `imul`, a parity test, `cmovne` and addition. Candidate text fell from 1450 to 696 bytes. The predicted larger benefit with shared inputs held. Releasing the last reference makes even a read-only fold more expensive on unique lists. The same computation gave different measured costs depending on who paid for destruction.

All six workloads selected R1 as cheapest qualifying reference. O0 missed throughout. D1 already ran at 10.2% of R3 time on 4096 shared elements (paired interval 10.1–10.2%). The following comparisons use the cheapest qualifying flag per scope. The six workloads share one set of build observations.

| Scope | Reference ms | Derived ms | Paired D/R and interval |
| --- | ---: | ---: | --- |
| C | R1 47.46 | Dz 41.55 | 0.876 [0.845, 0.897] |
| Candidate | R1 174.35 | D1 167.77 | 0.961 [0.953, 0.973] |
| Serial clean | R1 586.49 | Ds 579.84 | 0.991 [0.987, 0.992] |
| Lake release edit | R3 539.28 | D3 538.64 | 1.002 [0.9996, 1.005] |

**Conclusion.** The fusion identities remove intermediate structures that survived Lean specialisation. C work fell materially but only about 1% of a clean serial build was saved. The [Lake edit test](raw/Fusion/incremental.csv) rebuilt both Lean modules, with no clear saving. No-change medians were about 135 ms for both. For the next family retain both regimes as a disposal control and isolate operation specialisation without changing traversal count. Check for identical machine code before interpreting small differences.
