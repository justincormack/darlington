# Experiment 01 — Lean source-to-C optimisation characterisation

## Brief for Codex

Read the [project README](README.md) first. This is an exploratory experimental session. Build a small reproducible suite measuring how explicitly optimised Lean source changes generated code, runtime performance and the work done by the downstream optimiser.

Use the standard Lean toolchain. Do not modify Lean or LLVM, implement a general transformation engine, or design a comprehensive artefact schema in this session. Be willing to adjust the examples in response to what the compiler actually produces. Explain material departures from the plan in the final report.

## Research questions

**At a fixed runtime target, how much recurrent compilation work does a retained source transformation save compared with the cheapest measured way to compile the reference?**

1. What source-level transformations survive into materially different generated C, and which are already performed by Lean?
2. With identical C compiler flags, how do alternative Lean implementations compare at runtime and in compilation cost?
3. Which compiler settings minimise compilation cost for each implementation at the reference release build's runtime target?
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

Work through the families in the order below. Start with fusion and higher-order reduction to test how much work Lean already does. Collection updates and expression evaluation then introduce ownership and static information as separate factors. The fifth family is optional.

| Family | Reference form | Explicitly transformed form | Main questions |
| --- | --- | --- | --- |
| Collection pipeline | Separate map, filter and reduction on a list or array | An explicitly fused traversal with an accumulator | Intermediate allocations, closure applications, loop fusion |
| Higher-order reduction | General fold or reduction with a supplied operation/instance | Concrete specialised operation and traversal | Specialisation, boxing, call overhead, algebraic simplification |
| Collection update/build | Straightforward functional update of an indexed collection | Equivalent single-owner/tail-recursive construction or reuse-friendly algorithm | Reference counting, exclusive-use checks, copying, allocation |
| Expression evaluation | Evaluate a small expression AST or instruction stream with a runtime variable environment | Partially evaluate a fixed expression/program, retaining dynamic inputs | Eliminate interpretation and dispatch; inspect the effect of static information |
| Optional: fixed-width arithmetic or binary parsing | Straightforward specification-oriented implementation | Explicit bounded/arithmetic representation, loop or check elimination with justified preconditions | Unboxing, representation, bounds checks, proof or test obligations |

The optimised variants must be intelligible Lean source, stored explicitly in the repository. They may be manually written or agent-generated. A general-purpose source-to-source transformation tool is not required.

For each family:

- Provide a **reference** (R) that is simple, correct and reasonably idiomatic. If a deliberately inefficient specification is useful, retain it as an additional variant rather than making it the sole baseline.
- Provide a **derived** (D) implementation that makes the high-level transformation explicit without relying on special optimisation attributes when practical.
- Provide an **annotated** (A) variant where there is a natural mechanism for requesting the same effect from Lean, for example `@[specialize]` or `@[inline]`. Do not force an annotated variant for unsuitable examples.
- Treat a compact hand-written C baseline (N) as optional for one or two examples, where it helps identify remaining lowering or runtime overhead. Match interface semantics, allocation obligations, integer widths and input representation or document the differences. Clearly label this as a contextual comparison, not a source-transformation result.

Before inspecting generated code, record each transformation's assumptions and predictions in `NOTES.md`. Predict which differences will survive Lean compilation, how allocations and calls will change, and the likely effect on runtime and compilation cost. Keep these predictions when revising an example.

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

If time is limited, complete the supported matrix for the first two families before adding more. Include O0 as a diagnostic and flag any case where it meets the runtime target. Report missing cells and limit claims to the settings measured. Keep CPU targeting fixed in this session.

Retain a hash of each C artefact and ensure it is identical across the different C optimisation levels. Do not regenerate the C for every flag setting. A separate experiment may regenerate the C under different Lean flags or attributes.

Use an ordinary Lake release build of R to set the runtime target for each workload. Run it through the same harness and record its effective settings. Investigate differences from manual O3. If Lake uses a different set of C optimisation flags, include those flags for all variants in the controlled matrix where possible. Document any remaining build differences.

### Isolation and measurement

Give each variant its own Lean module and C compilation unit with the same concrete entry-point interface. Compile the harness separately and keep its object and shared dependency objects fixed. Link exactly one candidate into each timed executable and verify that the measured call reaches it. Keep variant-specific helpers in the candidate unit so their compilation cost is included. Use a separate executable for differential tests. If a wrapper or module boundary changes optimisation opportunities, preserve a comparable all-in-one Lake build for context.

Do not rely on a single executable's total code size or total build time when a large fixed runtime dominates. Measure candidate object/function text size where possible; report total executable size separately. Check for duplicated or unused implementations where relevant.

Compare elapsed time at three scopes. Record CPU time and peak memory where available.

| Scope | Measurement |
| --- | --- |
| C compilation | Compile the retained candidate C file to an object. |
| Candidate compilation | Add the candidate's Lean elaboration and C emission time to its C compilation time. Measure Lean separately for each variant and reuse those samples across flag settings. |
| End-to-end build | Time a clean build including linking, recording link time separately. For at least one representative family also compare incremental rebuilds after equivalent small source edits and a no-change build. |

Time repeated Lean invocations and end-to-end builds in separate output directories so they cannot replace the retained C file. Keep diagnostic tracing out of timed builds. Split Lean elaboration, proof checking and lowering only where reliable instrumentation permits. Record transformation generation and separate proof work where measurable, identifying which costs recur. Describe agent effort qualitatively if precise timings are unavailable.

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

Inspect the generated C and Lean IR before running the runtime pilot. Follow the hot function and its reachable callees. Append revised runtime predictions to `NOTES.md` with the observations that changed or confirmed the initial predictions. Include representative extracts and compare both sets of predictions with the eventual measurements.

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

### Collection ownership

Where the candidate can reuse input storage, run each size in both regimes with identical input values.

- **Unique ownership.** Prepare a fresh input for each invocation outside the timed region and transfer the only live reference to the candidate. A batch container that retains the input during the call can defeat this control.
- **Shared ownership.** Retain another reference and read the original after the call to check that it remains unchanged.

Check ownership at the point of use in an untimed diagnostic run, for example with [Lean's sharing diagnostics](https://lean-lang.org/doc/reference/latest/Run-Time-Code/Reference-Counting/). Record what was verified. Keep result consumption and destruction at the same timing boundaries for all variants and document which costs are included. Report the two regimes separately.

### Sampling

- Warm up and adjust batch length to dominate timer overhead. Start with at least five independent rounds per workload, timing each configuration and the release baseline once per round. A batch counts as one sample.
- Randomise order within rounds with a recorded seed. Use the same paired design for repeated compilation measurements within each cache regime. Retain round identifiers so ratios can be computed from matched samples.
- Record raw samples, units, sample counts and a robust central value plus spread (e.g. median and IQR).
- Keep hardware, CPU affinity/load conditions where controllable, runtime configuration and input seed constant across paired comparisons. Note thermal/frequency and shared-host limitations.
- Report time per operation or throughput appropriate to the workload; code size and memory metrics where feasible.
- Collect hardware counters (instructions, cycles, cache/branch events) or dynamic allocation measurements if available without excessive instrumentation work. Do not treat subprocess RSS or C allocation-site counts as precise allocator statistics.

## 6. Analysis

### Compare costs at a fixed runtime target

Analyse each workload separately, including size and ownership regime. Exclude configurations that fail correctness checks or whose assumptions do not hold.

1. **Set the target.** Use time per operation. A configuration qualifies if it runs at most 5% slower than the ordinary Lake release build of R. This exploratory tolerance also admits faster configurations.
2. **Find the cheapest settings.** For R, D and any A, search all measured settings for the lowest median compilation time among qualifying configurations. Repeat for each cost scope in section 3, keeping clean and incremental builds separate. Include the ordinary release build itself wherever costs are comparable.
3. **Compare the winners.** Report D/R and A/R compilation-time ratios at each scope. For example, if R at O2 meets the target and costs less to compile than D at O1, beating R at O3 alone establishes no compilation saving. If no configuration qualifies for a variant, report that outcome.
4. **Show the trade-offs.** Report the Pareto frontier across runtime, candidate compilation time and candidate text size for all eligible configurations. A point belongs on the frontier if no other point is at least as good on all three measures and better on at least one. Mark points that miss the runtime target or are indistinguishable within measurement noise.

### Account for uncertainty

For runtime relative to release and compilation cost relative to R, report the median of paired ratios and an uncertainty interval. For example, bootstrap whole matched rounds to obtain a 95% interval. Preserve the shared Lean timing sample across flag settings when computing candidate totals. Document the method, seed and sample counts.

Use the initial rounds to screen configurations. If an interval crosses 1.05 for runtime or 1.00 for compilation cost, or several settings could be cheapest, run additional paired rounds for the contenders and their baselines. Include any cheaper reference setting whose runtime interval overlaps the target. Choose the follow-up sample count in advance and use these fresh rounds to assess the shortlisted comparisons.

Treat a configuration as meeting the target when the upper runtime ratio bound is at most 1.05. Claim a saving only when the upper cost ratio bound is below 1.00 and no unresolved cheaper reference could change the conclusion. Report unresolved comparisons as inconclusive.

### Explain the result

Compare R, D and A at identical flags to isolate source effects. Compare D at O1 and O3 to assess remaining dependence on downstream optimisation. Retain D/O1 versus R/O3 as a diagnostic comparison. Use C, IR and assembly to explain the results and avoid attributing a change to a particular compiler pass without evidence.

Answer two questions independently for each transformation.

- **What enabled the change?** Identify the information or reasoning used, such as a fusion identity, a concrete operation, unique ownership or a fixed input program. Record what Lean already did, what required annotations or downstream optimisation, and what proved difficult to express.
- **What recurrent work did it save?** State the measured change at each compilation scope and any runtime, size or memory trade-offs. For instance, specialising an interpreter can remove dispatch using knowledge of a fixed program. That runtime gain can coexist with unchanged or higher compilation cost.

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
    NOTES.md                     # initial and revised predictions, decisions, failed avenues
    results.csv                  # configuration-level data and/or index
    raw/                         # raw timings or path to retained data
    report.md                    # findings
```

Provide documented commands for running the smoke test, reproducing one benchmark family, and running the complete suite. Keep useful representative C/IR/assembly outputs in the repo or an explicitly documented reproducible artefact directory. Avoid committing huge compiler caches, binaries, or machine-specific build output. Record what is retained versus regenerated. Prefer dependency-light tooling and simple CSV/JSON for data; no new database or permanent transformation schema.

The report should contain:

1. A concise outcome summary, including negative or inconclusive findings.
2. Toolchain, hardware, methodology, actual settings and reproduction instructions.
3. Source variants and correctness evidence (tested domains and proof status).
4. Per-workload performance, size and compilation costs, including ownership checks and Pareto frontiers.
5. Initial and revised predictions compared with measurements, illustrated by C/IR/assembly extracts.
6. Release targets, cheapest qualifying settings for each variant and cost scope, paired ratios and uncertainty.
7. What enabled each transformation, what recurrent work it saved and limits of the attribution.
8. Practical obstacles to expressing transformations in Lean and controlling implementation choices.
9. Recommendations for the next experiment based on actual results.

Commit source, scripts, notes, data and report in sensible increments in the experiment repository when operating in one. Do not push or modify an unrelated branch. The experiment is complete when the results are reproducible and the research questions can be addressed honestly, not when a predetermined performance target is met.

## 8. Scope and possible next steps

Budget the initial session around the smoke test plus the four core families. If time is limited, complete fusion and higher-order reduction first, then collection updates, then interpreter specialisation. If spare time remains, an additional proof, a larger benchmark or one hand-written C baseline is more valuable than a complicated harness.

Defer the following until the results justify them:

- A configurable minimal Lean compiler pipeline.
- General source transformation libraries or agent orchestration.
- Proof-carrying resource-management or native implementations.
- The detailed dependency/invalidation model for derived code.
- Selecting alternative implementations across builds, hardware targets and workloads.
- Production profiling and a continuous optimisation backlog.
- Rust integration.

The initial goal is to learn where the boundaries really lie: what we can make explicit in readable source, what Lean already lowers efficiently, and what work the C compiler still needs to do. Use those findings to choose the next research question.
