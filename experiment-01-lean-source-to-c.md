# Experiment 01 — Lean source-to-C optimisation characterisation

## Brief for Codex

Read the project README first. This is an exploratory experimental session, not the construction of the eventual improvement environment. Build a small reproducible suite measuring how explicitly optimised Lean source changes generated code, runtime performance and the work done by the downstream optimiser.

Use the standard Lean toolchain. Do not modify Lean or LLVM, implement a general transformation engine, or design a comprehensive artefact schema in this session. Be willing to adjust the examples in response to what the compiler actually produces. Explain material departures from the plan in the final report.

## Research questions

1. What source-level transformations survive into materially different generated C, and which are already performed by Lean?
2. With identical C compiler flags, how do alternative Lean implementations compare at runtime and in compilation cost?
3. Can a transformed implementation reach the original implementation's release-build performance with a less expensive C optimisation pipeline?
4. Which costs are attributable to Lean-specific lowering and optimisation, and which are attributable to C optimisation and linking?
5. What useful signals can we obtain from generated C and Lean IR before running benchmarks?
6. Which improvements are straightforward to express in ordinary Lean, which rely on compiler attributes, and which call for an additional language or runtime mechanism?

The goal is informative results, including negative results. An attractive speedup on one kernel alone is not sufficient.

## 1. Establish the toolchain and instrumentation

Use a recent stable Lean 4 release, pinned in `lean-toolchain`, with a minimal Lake project. Prefer the standard library and no mathlib dependency initially unless a clear proof requirement justifies it.

Record exact Lean, Lake, C compiler and linker versions, compiler paths, target triple, CPU model and instruction features, OS, and relevant runtime/build settings. Record actual compile and link command lines. Keep the C compiler, target settings, prebuilt Lean runtime and unrelated dependencies fixed across the core experiment.

Lean can emit C directly using `lean --c=Module.c Module.lean`; with project imports, use the appropriate Lake environment/build invocation. Lake's generated C and native object outputs can also be used. Determine the supported options and actual output layout for the pinned version.

Useful starting points:

- Lean toolchain: https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/
- Lake's `moreLeancArgs`: https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/
- Lean reference counting and `trace.compiler.ir.result`: https://lean-lang.org/doc/reference/latest/Run-Time-Code/Reference-Counting/
- Specialisation attributes: https://lean-lang.org/doc/api/Lean/Compiler/Specialize.html
- Compiler rewrite theorem mechanism: https://lean-lang.org/doc/api/Lean/Compiler/CSimpAttr.html

First perform a smoke test that:

- Compiles an independently callable Lean function and a small benchmark harness.
- Captures its emitted C, compiler IR and an assembly or disassembly view.
- Compiles the exact same C artefact with at least two different optimisation levels.
- Demonstrates that the intended function executes and returns the same result.
- Times Lean-to-C, C-to-object and linking separately.
- Checks verbose compiler invocation for conflicting flags, implicit LTO or other confounding settings.

Use `leanc` or the appropriate compiler with the flags needed for the pinned Lean runtime ABI. Keep non-optimisation flags constant (including assertion settings). Disable LTO for the main comparison so that the C compilation and linking stages remain separate. If compiler/runtime details prevent an intended measurement, report the limitation rather than invent an attribution.

Do not spend the session on toolchain modifications. If the toolchain is not usable, document the blocker and what can still be measured.

## 2. Construct the benchmark suite

Aim for four or five compact benchmark families covering different mechanisms, each large enough to produce meaningful differences. Start with the first four; make the fifth optional if time permits.

| Family | Reference form | Explicitly transformed form | Main questions |
| --- | --- | --- | --- |
| Collection pipeline | Separate map, filter and reduction on a list or array | An explicitly fused traversal with an accumulator | Intermediate allocations, closure applications, loop fusion |
| Collection update/build | Straightforward functional update of an indexed collection | Equivalent single-owner/tail-recursive construction or reuse-friendly algorithm | Reference counting, exclusive-use checks, copying, allocation |
| Higher-order reduction | General fold or reduction with a supplied operation/instance | Concrete specialised operation and traversal | Specialisation, boxing, call overhead, algebraic simplification |
| Expression evaluation | Evaluate a small expression AST or instruction stream with a runtime variable environment | Partially evaluate a fixed expression/program, retaining dynamic inputs | Eliminate interpretation and dispatch; inspect the effect of static information |
| Optional: fixed-width arithmetic or binary parsing | Straightforward specification-oriented implementation | Explicit bounded/arithmetic representation, loop or check elimination with justified preconditions | Unboxing, representation, bounds checks, proof or test obligations |

The optimised variants must be intelligible Lean source, stored explicitly in the repository. They may be manually written or agent-generated. A general-purpose source-to-source transformation tool is not required.

For each family:

- Provide a **reference** (R) that is simple, correct and reasonably idiomatic. If a deliberately inefficient specification is useful, retain it as an additional variant rather than making it the sole baseline.
- Provide a **derived** (D) implementation that makes the high-level transformation explicit without relying on special optimisation attributes when practical.
- Provide an **annotated** (A) variant where there is a natural mechanism for requesting the same effect from Lean, for example `@[specialize]` or `@[inline]`. Do not force an annotated variant for unsuitable examples.
- Treat a compact hand-written C baseline (N) as optional for one or two examples, where it helps identify remaining lowering or runtime overhead. Match interface semantics, allocation obligations, integer widths and input representation or document the differences. Clearly label this as a contextual comparison, not a source-transformation result.

For each example record the transformation hypothesis, expected impact on generated code, and assumptions. Include at least two genuinely different mechanisms, not five copies of the same loop benchmark.

For interpreter specialisation, explicitly retain the fixed input program and the transformed source. Test several dynamic inputs. If time permits test a second fixed program to check whether the approach is more than a single hand-crafted case. Do not include one-time specialisation/generation in the timed execution but report its cost separately.

### Correctness

Ensure all selected implementations have matching observable semantics on the benchmark domain. Be careful with Nat versus fixed-width arithmetic, overflow, evaluation order, error handling, and assumptions about uniqueness or input length.

Use differential tests between variants on reproducibly generated inputs and edge cases. Record test counts, seeds and constraints. Include a simple machine-checked equivalence theorem for at least one pair if tractable within the session (for example, collection pipeline fusion). Place proofs separately so that the benchmark kernel can be compiled without rerunning proof search on every variant/flag combination.

If equivalence is only tested, state that clearly. No `sorry`, unsupported axioms or unsafe/native proof shortcut should be counted as a verified equivalence. A source theorem does not establish the correctness of emitted native code or resource bounds. Do not let a difficult proof prevent collection of otherwise useful characterisation data.

## 3. Compilation experiment

### Core matrix

For each applicable Lean variant, retain the generated C file once per fixed Lean compiler configuration. Compile that exact file with the downstream compiler flags below:

| Variant | -O0 | -O1 | -O2 | -O3 | -Os | -Oz |
| --- | --- | --- | --- | --- | --- | --- |
| Reference | yes | yes | yes | yes | yes | yes, if supported |
| Derived | yes | yes | yes | yes | yes | yes, if supported |
| Annotated | where applicable | where applicable | where applicable | where applicable | where applicable | where applicable |

If the matrix is expensive, first run O1, O3 and Os across the whole suite and fill in the other cells as useful. O0 is diagnostic, not the desired production end state. Report missing cells. Keep CPU targeting fixed in this session.

Retain a hash of each C artefact and ensure it is identical across the different C optimisation levels. Do not regenerate the C for every flag setting. A separate experiment may regenerate the C under different Lean flags or attributes.

Also establish an ordinary Lake release build baseline and record its effective settings. Explicitly investigate where this differs from a manual O3 pipeline.

### Isolation and measurement

Separate the benchmark harness from the candidate implementations where practical. Keep its compilation flags and dependency objects fixed throughout the core matrix. Compile only the candidate module at each C flag setting. Use independently callable concrete functions and confirm that the candidate is actually in the measured call path. If a wrapper or module boundary changes optimisation opportunities, note the difference and preserve a comparable all-in-one Lake build for context.

Do not rely on a single executable's total code size or total build time when a large fixed runtime dominates. Measure candidate object/function text size where possible; report total executable size separately. Check for duplicated or unused implementations where relevant.

Timing categories:

- Lean source elaboration and C emission combined, measured separately from the C compiler.
- Lean proof checking/elaboration versus compiler lowering, only if a supported profiler/instrumentation can distinguish them reliably. Otherwise report the combined time without pretending to separate it.
- C-to-object elapsed and CPU time, with peak memory where available.
- Link time and total build time.
- Ordinary development incremental rebuild time after a small candidate source edit for at least one representative example, and a no-change baseline if practical.
- Time spent generating transformations and checking proofs when available; record agent effort qualitatively or with meaningful measurements rather than fabricated precise timings.

Repeat compilation measurements enough to identify noise. Separate cold from warm-cache results or label the cache regime. Avoid silently including dependency builds in only one variant. Use fresh output paths or remove candidate outputs for forced recompilation tests and never discard a valid cache by accident in incremental tests. If file sizes are too small to measure reliably, aggregate repeated independent compilations, or introduce a clearly identified larger example; do not infer precise speedups below the noise floor.

### Optional Lean optimisation controls

Inspect which inlining, specialisation, borrowing and other relevant options are actually supported by the pinned Lean version. Use a small diagnostic comparison to understand them.

Do not assume an O0-style Lean profile exists, disable all optimisations blindly, or change internal compiler code. The core matrix holds Lean's toolchain and settings constant except for the explicitly annotated alternatives. Any experiments varying Lean options should be separately labelled and retain their own emitted C and IR.

## 4. Capture and inspect intermediate artefacts

For each candidate, preserve or make reproducibly obtainable:

- Original Lean source and optional properties/proofs.
- Generated C.
- Relevant Lean compiler IR (the documented `trace.compiler.ir.result` option is a starting point; verify it on the installed version).
- Assembly or disassembly under at least O1 and O3, and another level if an anomaly is informative.
- Compiler invocation, target details, artefact hashes.

Inspect the generated C before interpreting the benchmarks. Follow the actual hot function and its reachable callees, not just a file-wide count. Include short representative code extracts and describe differences.

Useful indicators include:

| Indicator | What to look for |
| --- | --- |
| Allocation | `lean_alloc_*`, constructor allocation, new arrays, intermediate collections |
| Ownership | `lean_inc*`, `lean_dec*`, exclusive-use checks and storage reuse |
| Representation | Boxing/unboxing, generic values versus machine-sized scalars |
| Calls | `lean_apply_*`, closures, direct calls, specialised functions |
| Control flow | Tail recursion lowered to loops, branches, bounds checks, dispatch |
| Code growth | Duplicated specialised bodies, generated functions, C and object size |

Use a modest script for useful repeatable counts or normalised code comparisons if worthwhile. Distinguish static sites from dynamic execution counts and avoid simplistic token counting as a substitute for reading the code. Some operations may be hidden in runtime/library calls or expanded by the C compiler. Static IR/C indicators are hypotheses about performance, not proof of runtime costs.

Investigate at least one result where two apparently different Lean programs produce essentially equivalent lowered code, or report that no such case was observed. Investigate at least one result with a meaningful difference in lowered code.

## 5. Runtime methodology

Use a simple harness that generates deterministic inputs, keeps input generation out of timed regions, and consumes returned results so the work cannot be trivially eliminated. Check actual assembly or symbols to guard against constant folding or accidental benchmark removal. Do not hard-code all dynamic inputs in source. Loop results and checksums must remain semantically observable.

For each family use at least three input sizes or meaningful workload regimes (small, medium and large; or different data shapes if relevant). Choose sizes after a pilot such that the reference and derived variants can both be measured safely and meaningfully. Report if a reference exhausts stack or memory rather than silently changing its workload.

- Warm up and run repeat measurements; aim for at least 5 independent timed repetitions per configuration, adjusting batch length to dominate timer overhead.
- Randomise or interleave execution order with a reproducible seed where practical.
- Record raw samples, units, sample counts and a robust central value plus spread (e.g. median and IQR).
- Keep hardware, CPU affinity/load conditions where controllable, runtime configuration and input seed constant across paired comparisons. Note thermal/frequency and shared-host limitations.
- Report time per operation or throughput appropriate to the workload; code size and memory metrics where feasible.
- Collect hardware counters (instructions, cycles, cache/branch events) or dynamic allocation measurements if available without excessive instrumentation work. Do not treat subprocess RSS or C allocation-site counts as precise allocator statistics.

## 6. Analysis

For each family compare these pairs:

1. R versus D at the **same** C optimisation level: impact of changing source.
2. R versus A at the same level: impact of asking Lean to apply a transformation.
3. D at O1 (and optionally O0 or Os) versus R at O3: opportunity to displace C optimisation work.
4. D at O3 versus R at O3: maximum benefit relative to the conventional baseline in this experiment.
5. D at O1 versus D at O3: residual dependence on the downstream optimiser.

A useful summary for a workload is the ratio of D/O1 median runtime to R/O3 median runtime, and the corresponding C compilation-time ratio. Also report the full pipeline cost where measured; faster C compilation need not mean faster end-to-end compilation.

As an exploratory criterion, flag configurations where D at a cheaper optimisation level is within roughly 5% of the baseline release runtime (or faster) and C compilation is demonstrably cheaper, accounting for noise. This is a reporting threshold, not a universal success requirement. Record size and other trade-offs. If R also achieves the same result at O1, do not attribute the reduced compiler workload to transformation.

Classify outcomes qualitatively:

- Explicit source improvement survives into C and helps regardless of downstream optimiser.
- Existing Lean optimisation already produces substantially the same result.
- Source change exposes an opportunity only realised by the C optimiser.
- Explicit source replaces a measurable amount of recurrent compilation work.
- Improvements are conditional on input size/representation, or cost more in compile time, memory or code size.
- The required behaviour cannot be controlled conveniently in ordinary Lean.
- Inconclusive due to measurement or benchmark limitations.

Look for causal evidence in the C/IR/assembly and the comparisons, not just a correlation between flag level and timing. Avoid claiming a particular compiler pass was responsible unless there is supporting evidence.

## 7. Deliverables

Use a straightforward repo layout, adapting it to any existing conventions:

```text
README.md
lean-toolchain
lakefile.lean (or lakefile.toml)
Benchmarks/                      # reference and derived Lean implementations
Proofs/                          # where useful
scripts/                         # reproducible compile/measure/inspect runner
experiments/01-source-to-c/
    NOTES.md                     # decisions, assumptions, failed avenues
    results.csv                  # configuration-level data and/or index
    raw/                         # raw timings or path to retained data
    report.md                    # findings
```

Provide documented commands for running the smoke test, reproducing one benchmark family, and running the complete suite. Keep useful representative C/IR/assembly outputs in the repo or an explicitly documented reproducible artefact directory. Avoid committing huge compiler caches, binaries, or machine-specific build output. Record what is retained versus regenerated. Prefer dependency-light tooling and simple CSV/JSON for data; no new database or permanent transformation schema.

The report should contain:

1. A concise outcome summary, including negative or inconclusive findings.
2. Toolchain, hardware, methodology, actual settings and reproduction instructions.
3. Source variants and correctness evidence (tested domains and proof status).
4. Per-family performance, size and compilation timing tables or plots.
5. Concrete C/IR/assembly observations explaining representative cases.
6. Comparison of ordinary and selective optimisation pipelines.
7. What work appears to have been moved out of the compiler, what remains, and limits of the attribution.
8. Practical obstacles to expressing transformations in Lean and controlling implementation choices.
9. Recommendations for the next experiment based on actual results.

Commit source, scripts, notes, data and report in sensible increments in the experiment repository when operating in one. Do not push or modify an unrelated branch. The experiment is complete when the results are reproducible and the research questions can be addressed honestly, not when a predetermined performance target is met.

## 8. Scope and possible next steps

Budget the initial session around the smoke test plus the four core families. If time is limited, complete the full analysis of two or three families before adding more examples. If spare time remains, an additional proof, a larger benchmark or one hand-written C baseline is more valuable than a complicated harness.

Defer the following until the results justify them:

- A configurable minimal Lean compiler pipeline.
- General source transformation libraries or agent orchestration.
- Proof-carrying resource-management or native implementations.
- The detailed dependency/invalidation model for derived code.
- Selecting alternative implementations across builds, hardware targets and workloads.
- Production profiling and a continuous optimisation backlog.
- Rust integration.

The initial goal is to learn where the boundaries really lie: what we can make explicit in readable source, what Lean already lowers efficiently, and what work the C compiler still needs to do. Use those findings to choose the next research question.
