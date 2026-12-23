# Experiment 01 — Lean source to C

**Explicit source changes improved execution much more consistently than rebuilds.** Fusion cut the clean serial build by about 1%. Specialising a fixed expression cut it by about 5–6%, but the incremental benefit disappeared within measurement uncertainty when the reference reused a compiled interpreter. The best next test is whether a semantic property can justify a useful rewrite across source changes at a tolerable maintenance cost.

[Reproduction and measurement details](method.md) · [Predictions and adjustments](NOTES.md) · [Original questions](../../experiment-01-lean-source-to-c.md) · [Next experiment](../../experiment-02-property-driven-updates.md)

### Results at a glance

The first two columns give paired median derived/reference runtime ratios at O3 on 4096 elements. Lower is better. The last column compares the cheapest settings meeting the ordinary Lake reference runtime target within 5% for shared inputs at that size. Candidate cost covers Lean through object generation. These are separate comparisons.

| Transformation | Shared runtime | Unique runtime | Candidate build |
| --- | ---: | ---: | ---: |
| List fusion | 0.101 | 0.419 | 0.961 |
| Concrete reduction | 0.087 | 0.367 | 0.982 |
| Sparse update | 0.967 | 0.258 | 0.997, inconclusive |
| Fixed expression | 0.088 | 0.368 | 0.840 |

All 54 manual configurations ran on three sizes and two ownership regimes. None at O0 met the target. O1 often sufficed, including for the unmodified fusion reference. The derived expression also did well at Oz. The choice of reference flags matters most when savings are small. The independent checksum implementation agreed on all 4872 runtime batches including the four Lake baselines.

**Limits.** These are small kernels on one x86-64 host and one pinned Lean distribution. The scope labelled clean is a serial compiler replay. Only the two edit studies measure ordinary Lake incremental builds. We measured Lean elaboration and lowering together. The timings cannot assign savings to individual passes. Except for the printer invocation, we did not measure discovery effort or long-term maintenance. We omitted the optional fifth family and handwritten C comparison to investigate interpreter caching instead.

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

## 02. Specialising a higher-order reduction

**Aim.** Is writing a concrete recursive loop necessary to remove a function call per element? Compare an ordinary recursive reducer R, the same function with `@[specialize]` (A), and a concrete loop D, all multiplying by 16777619 then XORing the next UInt64. Holding the traversal fixed avoids the intermediate collections from the fusion example.

**Results.** [All three](../../Benchmarks/Reduction/) passed the entry probes, differential tests and a [proof by induction](../../Proofs/Reduction.lean) with a generalised accumulator. Unlike the standard fold, our unannotated helper kept the function argument. Its hot C path is equivalent to the following excerpt with shorter variable names.

```c
boxed = lean_box_uint64(acc);
next = lean_apply_2(step, boxed, head);
acc = lean_unbox_uint64(next);
```

The annotation produces a second worker in the Lean IR. Its C keeps the accumulator in a scalar. At O3, both A and D include `imul $0x1000193,%rax,%rax` and `xor 0x8(%rdx),%rax` in the same 104-byte entry point. Their linked kernel disassembly matches at O1, O2, O3 and Os. Reproduce with `objdump --disassemble=darlington_kernel` on each executable in `.lake/experiment/Reduction/`. The generic body in A increases O3 object text to 1205 bytes against 637 for D and 922 for R. The linker drops that unused body. At 4096 shared elements, whole-process O3 counters give about 166 million instructions for both A and D against 294 million for R.

| Length | Ownership | Lake R | R3 | A3 | D3 | D1 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 256 | shared | 3.09 | 3.09 | 0.26 | 0.26 | 0.27 |
| 256 | unique | 4.32 | 4.30 | 1.43 | 1.41 | 1.45 |
| 4096 | shared | 51.69 | 49.18 | 4.26 | 4.26 | 4.26 |
| 4096 | unique | 69.00 | 69.28 | 25.45 | 25.45 | 25.44 |
| 32768 | shared | 416.54 | 415.98 | 34.32 | 34.21 | 34.64 |
| 32768 | unique | 576.53 | 584.90 | 190.58 | 189.43 | 193.65 |

Medians in microseconds per list. See [ratios and frontiers](Reduction/results.csv), [costs](Reduction/costs.csv) and [selection](Reduction/selection.csv).

For shared inputs at all sizes, D1 took 166.19 ms for the candidate against R1 at 169.74 ms, a paired ratio of 0.982 [0.970, 0.994]. A1 took 172.61 ms, ratio 1.019 [1.009, 1.021]. For unique inputs the cheapest confirmed candidate reference was R2 at 171.39 ms. D1 still saved time, while A1 was inconclusive. The lowest clean medians across all workloads were D1 at 577.92 ms, R2 at 581.69 ms and As at 586.50 ms. The D/R interval [0.986, 1.0004] crosses parity.

**Conclusion.** Prefer the annotation where generic reuse matters. It gave the same optimised loop without maintaining a second implementation. D saved a few milliseconds of compiler work in this isolated module, with no clear clean build saving. For the update benchmark, isolate the cost of copying by returning the whole array and consuming and releasing that result outside the timed window. Verify the actual copy path because a static call site alone was misleading for A.

## 03. Sparse array updates

**Aim.** Can a local change to which array we read let Lean reuse storage? R reads the original snapshot, D the current output. Both increment every sixteenth element with wraparound. Each index is visited once. Repeated indices could make the two readings differ.

**Results.** Both [implementations](../../Benchmarks/Update/) passed 264 whole-array comparisons including a check against an indexed list specification. Equivalence here is tested. The [array harness](../../Benchmarks/UpdateMain.lean) converts the list to an array before the clock starts, then reads the whole result and releases it after the clock stops. Per-input preparation remains outside timing.

The reference calls `lean_inc_ref` before giving its loop two aliases of the same input. D passes a single owned array. Both use `lean_array_set`. At O3 the object still references `lean_copy_expand_array_nonlinear` and both bounds panic paths. A diagnostic counted destinations failing `lean_is_exclusive` immediately before set, which selects the copy path in the pinned runtime header. Across 23 calls per variant and regime at size 256, the count per call was one for both shared cases, one for R unique and zero for D unique. The derived object has 1048 bytes of O3 text against 1253 for R.

| Length | Ownership | Lake R | R1 | D1 | R3 | D3 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 256 | shared | 0.204 | 0.199 | 0.197 | 0.205 | 0.195 |
| 256 | unique | 0.345 | 0.338 | 0.114 | 0.347 | 0.103 |
| 4096 | shared | 2.84 | 2.94 | 2.91 | 2.86 | 2.77 |
| 4096 | unique | 5.12 | 5.21 | 1.55 | 5.13 | 1.32 |
| 32768 | shared | 24.30 | 25.00 | 24.37 | 24.05 | 23.98 |
| 32768 | unique | 44.52 | 45.63 | 12.92 | 44.45 | 11.60 |

Medians in microseconds per array. See [ratios and frontiers](Update/results.csv), [costs](Update/costs.csv) and [selection](Update/selection.csv).

O1 was the cheapest qualifying setting for both variants in five regimes. D1 reduced median C compilation from 46.92 to 46.07 ms (paired ratio 0.982 [0.976, 0.985]). The candidate ratio was 0.997 [0.990, 1.016] and the clean ratio 1.001 [0.991, 1.010]. At 32768 shared elements R1 overlapped the target. Comparing only with the confirmed R2 candidate would suggest a saving, but R1 could erase it.

**Conclusion.** Precisely which value stays live matters. D removed a copy on unique inputs, with little benefit on shared ones. On unique inputs R must also drop the old array inside the kernel. The runtime difference includes both copying and release costs. There is no reliable overall build saving. In the interpreter test use the same traversal for both variants and keep the shared input comparison as a way to see computation without last-reference disposal.

## 04. A fixed arithmetic interpreter

**Aim.** How much of the work done on each list element can we perform once when its program is known? Keep the program static in both [variants](../../Benchmarks/Expression/). R interprets a constant syntax tree. A [Lean printer](../../scripts/Specialise.lean) emits the corresponding expression for D. Each input value remains dynamic.

**Results.** The one-time printer invocation including Lean startup and elaboration took 151 ms wall and 150 ms CPU. The test module including both [proofs](../../Proofs/Expression.lean) took 195 ms wall in a separate check. These single observations exclude writing the printer. Lean proved equivalence for the measured program on all UInt64 lists and for a second program on all UInt64 values. The first also passed 264 differential tests and both ownership probes. The second was a correctness check only.

Lean lifted the tree into closed constants. R still calls `eval` from inside the fold at O3. D computes `(x + 7) * (x + 11) + x * 13` with UInt64 wraparound. Its O3 loop uses one multiply and address arithmetic for the additions and multiplication by 13. The object contains 736 text bytes against 1543 for R. At 4096 shared inputs, whole-process instruction counts were about 170 million for D3 and 310 million for R3.

| Length | Ownership | Lake R | R1 | D1 | R3 | D3 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 256 | shared | 2.86 | 3.02 | 0.25 | 2.93 | 0.25 |
| 256 | unique | 4.03 | 4.14 | 1.40 | 4.09 | 1.41 |
| 4096 | shared | 46.23 | 49.00 | 4.02 | 46.01 | 3.99 |
| 4096 | unique | 67.81 | 70.06 | 25.06 | 68.15 | 25.19 |
| 32768 | shared | 378.58 | 392.26 | 31.79 | 376.08 | 31.71 |
| 32768 | unique | 530.32 | 545.25 | 192.27 | 531.10 | 190.72 |

Medians in microseconds per list. See [ratios and frontiers](Expression/results.csv), [costs](Expression/costs.csv) and [selection](Expression/selection.csv).

Dz was the cheapest confirmed candidate across the six workloads at 165.12 ms, narrowly ahead of D1 at 165.18 ms. The qualifying reference cost 193.33–196.81 ms. For the 4096 shared case the paired ratios were 0.754 [0.747, 0.756] for C, 0.840 [0.821, 0.844] for the candidate and 0.942 [0.935, 0.947] for the clean build. The latter fell from 611.05 to 575.63 ms.

**Conclusion.** With this whole-module boundary, avoiding interpretation reduced both runtime and recurrent compilation. At the 4096 shared candidate medians it takes about five recompilations to recover the 151 ms generation step alone, ignoring runtime benefits, validation, development and maintenance. The reference pays for compiling the interpreter and its type definitions on every forced rebuild. An application may already have these cached. Test that boundary before extrapolating this result to development builds.

## 05. Does the interpreter build saving survive caching?

**Aim.** The strongest clean build result charged R for repeatedly compiling a generic interpreter. Measure a more typical development task, changing one literal with the interpreter already built.

**Method.** [The edit runner](../../scripts/edits.py) makes three private Lake projects from the expression sources. The cached variant moves Expr and eval into Candidate.Interpreter and imports it. Each round changes 7 to the same new literal (8 through 21) in the whole, cached and already specialised sources. We time `lake build` with its normal release flags in shuffled order, exclude generation and proof, verify reuse of the interpreter object and compare output checksums on 13 lists of length 4096 after every edit. These are edit costs only. The cached layout was not part of the runtime matrix.

**Results.** All 42 builds returned matching results within their round. The last nine rounds gave the following medians. [Raw edit data](raw/edits.csv) includes the first five screening rounds and Lake job times, which can overlap.

| Layout | Wall ms | CPU ms | Paired specialised / layout wall ratio |
| --- | ---: | ---: | --- |
| Whole interpreter | 640.24 | 541.91 | 0.838 [0.835, 0.844] |
| Cached interpreter | 538.57 | 507.81 | 0.997 [0.992, 1.001] |
| Specialised | 536.76 | 508.86 | 1 |

**Conclusion.** Separating the stable interpreter removed nearly all of the measured rebuild difference. Against the cached reference, the CPU ratio of 1.004 [0.992, 1.014] also crossed parity. Even before charging for regenerating or rechecking a changed program, we found no clear incremental compilation saving. The five-recompilation estimate above applies only when the whole interpreter really is recompiled. Future comparisons should establish the ordinary cached reference first.
