# Experiment 33 — Predictable lowering, explicit abstractions and machine-code correspondence

**Can a deliberately chosen typed representation realise explicit implementation choices with a small predictable normalisation and backend pipeline, while making machine-code correctness easier to establish?**

[Experiment 28](experiments/28-compiler-decomposition/report.md) showed why simply disabling optimisation in Rust is not equivalent to designing a language with minimal optimisation. Explicit AVX2 intrinsics dramatically increased reliance on ordinary LLVM inlining and cleanup because source abstractions survived into the emitted IR. Inlining without cleanup even exceeded a 4 KiB stack bound in two bitmap workers. A short explicit middle-end recipe worked well for some vector implementations. The optimising register allocation path remained very valuable, while choice of allocator within it had relatively small effects. Machine IR could be replayed at selected checkpoints.

[Experiments 29–31](experiments/31-producer-evidence/report.md) then showed that mathematical arguments transfer readily, but connecting them to arbitrary lowered code takes work. Automatic recovery of ordinary state was usually preferable to manually maintaining a map. A few unusual semantic relationships were valuable. This motivates testing both **predictable realisation of abstractions** and **predictable correspondence to concrete code** in a matched representation study.

Do not start by inventing a new general-purpose language or replacing the compiler. Use existing LLVM infrastructure and, if useful, a very small typed source/IR fragment with well-defined lowering. A conventional optimising compiler is the competitive reference. The question is whether a different representation removes the need to *rediscover* implementation decisions, not whether it can simply disable passes.

## 33.1 — Hypotheses and outcomes

1. The expensive contribution of the conventional optimiser to explicit source is partly elimination of implementation abstractions rather than discovery of a better algorithm. A primitive that is explicit in the chosen representation should not need heuristic inlining of a chain of wrappers to become a machine operation.
2. Once those abstractions are absent by construction, a small normalising pipeline plus sensible machine selection, allocation and lowering may deliver comparable performance. Test which middle-end transformations still matter.
3. An explicit representation may retain the relationships needed to validate machine code, or make ordinary recovery simpler. Can it reduce the cost of checking the same correctness claim, compared with unrestricted optimised Rust? Separate the effect of predictable code shape from the effect of extra evidence made available at lowering.
4. Are the guarantees stable under modest changes to the source, target/caller conditions and generated code? Does the marginal benefit justify the representation and lowering infrastructure?

Measure three primary outcomes independently.

- **Predictability.** How often does a frozen lowering recipe preserve the declared implementation commitments after an ordinary edit, without intervention?
- **Performance.** Which representations meet the fixed runtime and resource target for each class and placement?
- **Correspondence.** How much active work buys the same reviewed claim on the same set of implementations?

Measure build latency, size, memory use and maintenance cost alongside these outcomes. Report a fast implementation with an unresolved proof as such.

Before either study starts, follow the [joint reservation protocol](experiment-32-vector-semantics.md#sequence-and-independent-cases). Run 32 first so this study can use its frozen checker and cost records. Keep the 33 reserve separate, including independent source lineages, perturbations, faults and timing inputs. Public examples may overlap. If 32 leaves relevant operations open, proceed with the lowering and performance study and retain those correspondence gaps.

## 33.2 — Matched computations and implementation decisions

Use two primary lineages from Experiments 27–31 and one reserved transfer.

- **Bitmap scan.** Use explicit AVX2 nibble lookup and reduction, including partial words and short ranges. Keep indexed algorithms outside the matched comparison.
- **Packed stable compaction.** Use ordered permutation, count, modular sum and an explicit output store contract. Hold available buffer size fixed.
- **Transfer.** Reserve an independent adjacent-word transition loop or a scalar memory and control-flow kernel. Include a case where ordinary Rust already lowers directly and at least one meaningful helper or caller boundary with live values across it.

Keep scalar and fully optimised Rust controls. For each lineage freeze a strategy manifest before authoring variants. Record block width, loop and tail policy, arithmetic, lane operations, layout, permitted accesses, materialisation, caller obligations, fallback, ABI, features and results. Use equivalent operation-level decisions across representations. Record equivalent target substitutions. Score a source-level strategy change separately. If the compiler changes the intended strategy, retain it as an observed lowering outcome.

Freeze the exact mathematical contract (Lean model where available), independent oracle, input/ownership/alignment bounds, maximum stack/heap and memory effects if applicable. Include genuine short, tail/boundary, sparse/dense, clustered and shifted regimes and an over-reserved or withdrawn caller property where appropriate. Compare whole calls, including preparation, dispatch and return.

Use one or two matched strategies per task. Choose existing workers before seeing new times and preserve failed pilots. Freeze tools, author budgets, the primary recipe for each representation, the reference implementation and all commitments before releasing reserved edits. Register which facts an author or reviewer can see at each checkpoint.

## 33.3 — Construct explicit representations

Use the same semantics and ordinary build interface, and retain readable, reproducible artifacts. Distinguish making an optimisation explicit from reproducing exact compiler output.

| Representation | Implementation |
| --- | --- |
| H · ordinary source | Existing matched Rust source, including architecture intrinsics as appropriate. Compile normally and with selected pipelines as controls. |
| E · explicit source abstraction realisation | Equivalent Rust/C or a small typed source fragment with explicit static expansion/specialisation and direct scalar/vector primitives. Check for unintended wrapper calls or runtime policy arguments. |
| I · flat typed LLVM IR | Independently express operations, control flow, memory and vector data directly, with the same strategy. No hidden high-level object/cursor/wrapper machinery. |
| M · selected Machine IR | Express the relevant machine instructions with virtual registers and explicit control flow, memory operands, register classes and ABI constraints. Delegate register allocation and necessary late lowering. |
| A · assembly control | Existing or matched hand-written assembly, with explicit registers and instructions. Used to assess what is gained/lost by removing the remaining automatic work. |

**H, E and I are compulsory primary representations.** M is a bounded secondary investigation. A is a reference control. The main question is whether a readable E can reliably produce the useful properties of I. Keep independently authored I separate from LLVM IR emitted by H or E and saved for replay. Likewise distinguish independent M from a compiler checkpoint. An unavailable representation or failed construction remains visible.

### E — Realising source abstractions

Start with abstractions implicated by [Experiment 28](experiments/28-compiler-decomposition/backend/report.md). Its minimal AVX2 scan retained 36 static calls, while a short inlining and cleanup recipe removed all of them. Test the same wrapper, static parameter, conversion and aggregate-temporary patterns using the following mechanisms.

1. Establish H with ordinary Rust intrinsics and helpers. Record what depends on inlining or cleanup.
2. Implement E with explicit compile-time expansion or static generation. Keep names and helper structure in the maintained source. Inspect the first emitted IR to see whether wrapper calls and temporary storage remain.
3. Compare a direct vector primitive interface on the same operations. Separate any frontend or toolchain difference from the representation effect. Record which choices each mechanism guarantees, hints at, or leaves to optimisation.
4. If the existing mechanisms leave a specific gap, try a small typed generator for that gap under a predeclared budget. Stop when the gap is resolved or the budget expires.

Use public cases to compare the mechanisms. Nominate one E recipe before reserve release and retain all pilot costs and outcomes. Count an E failure if none qualifies. Do not substitute hand-edited I for missing generator output. Measure generated code growth and regeneration costs. For any generator, limit the grammar to the required widths, vector and memory operations, named values, control flow, interfaces, static parameters and relevant predicates. Make expansion deterministic, document erased information and report any introduced runtime work. Charge grammar, checker, lowering, failed attempts and toolchain adaptations.

### Commitments and perturbations

Before inspecting reserved builds, give each commitment a concrete predicate and an observation point. For example, require no runtime helper edge in the hot loop, no temporary stack object for a specified aggregate, a constant specialised operation with no runtime policy branch, the expected vector data flow and permitted access widths, and compliance with the stack bound including callees. Check the earliest emitted IR, post-normalisation IR and reachable linked code as appropriate. Distinguish materialisation from register spills. Record when a later pass repairs a missed early commitment. Allow equivalent instruction choices under the declared predicate.

Use the same one-at-a-time edits from the same base wherever applicable. Include helper extraction, naming an intermediate, changing an internal aggregate, reordering independent computations, adding a compile-time parameter and moving a constant across a helper boundary. Include a change in accumulator count as a separate matched stress case because it can change dependency chains. Apply it equally across representations, keeping the arithmetic valid. Use a fixed number of edits per family and register before release which ones preserve the primary strategy.

For H, E and I record the maintained edit and the nearest equivalent change at that level. If a high-level edit has no counterpart in I, report it as inapplicable and compare the shared edits separately. A required edit that an author cannot express is a failure. Record source edits erased before emission, identical binaries, rejected inputs and changed code. Count edits and distinct lowerings separately.

For each lineage publish the fraction of applicable reserved edits preserving each commitment and all commitments together on the first build. Also report the fraction meeting runtime targets and the joint fraction. Include build failures in the denominator and show unresolved cases explicitly. Measure manual repairs later. An unchanged or repaired result cannot replace an initial miss.

## 33.4 — Replay and separate middle-end from backend

Reuse Experiment 28's pinned compatible rustc/LLVM tools, target, CPU features, data layout, panic/overflow/debug configuration, ABI, relocations, linker/worker interface and independent caller. Reproduce the ordinary reference and its standalone IR/backend replay. Experiment 28’s final hash worker showed how an expanded pipeline can diverge from the compiler. Verify IR and machine state through supported tools, record exact hashes, reachable graphs, actual pass sequences and deviations. A different LLVM fork/version must not be treated as a change of representation alone. Preserve original strong full-compiler reference even when equivalent standalone replay cannot be obtained.

For fixed H, E and I input compare the smallest valid normalisation, the same short inlining and cleanup recipe and the conventional full middle-end. Use the fixed optimising backend first. Preserve direct fully optimised rustc as the strong ordinary reference. Compare pipeline effects within each representation and representation effects within each pipeline. Pick the primary reduced recipe from public pilots. Keep any further tuning separate. If different primary recipes were selected, report the matched common recipes as well.

### Which work remains?

Classify each consequential change by the work it achieved. A pass may serve several purposes. Use intermediate snapshots and bounded removal or substitution probes on identical inputs to support attribution. Mark inseparable bundles and unresolved causes.

| Work | Examples | Evidence to inspect |
| --- | --- | --- |
| Abstraction realisation | Helper expansion, static specialisation, wrapper erasure | First stage with direct operations and no unintended call or dispatch |
| Representation normalisation | Removing aggregate storage, copies or redundant conversions | Changes in allocations, loads, stores and conversions |
| Optimisation discovery | Unrolling, vectorisation, new loop transformations | Changes in the computation or traversal beyond the manifest |
| Target realisation | Legalisation, instruction selection, scheduling and allocation | Machine operations, live ranges, spills, frames and ABI |
| Physical layout | Block order, alignment and function placement | Linked addresses, fall-through and placement sensitivity |

For each, record whether the representation avoided the work, a deterministic expansion performed it, the author explicitly supplied it, or the conventional compiler profitably performed it. Include costs moved to source, generators and checking. A shorter pass list alone establishes little.

### Backend and bounded Machine IR pilot

On fixed post-middle-end bitcode, vary backend path with identical target/ABI. Compare normal optimising register-allocation path with lower effort or a small selection of supported allocator/late-pass controls. Account for bundled coalescing, scheduling, rewriting, block placement and legalisation rather than naming all benefit register allocation. Never remove mandatory ABI/selection/encoding operations. Compare machine code generated from virtual-register MIR with an equivalent physical-register version and assembly if the tools allow, and with ordinary compiled output.

Track three Machine IR activities independently.

1. **Inspection and replay.** Capture virtual and physical register checkpoints with the pinned tools. Use supported `llc -stop-before`, `-stop-after` and restart options. Round-trip unchanged objects first. If bytes differ, retain the unrestarted baseline and quantify restart effects before attributing anything to an edit.
2. **Editing.** Make one controlled edit to a compiler-produced checkpoint, using `-run-pass` or a supported restart. Compare with the unchanged restart at the same boundary. Record constraints and implicit state that must be preserved.
3. **Independent authoring.** Attempt one matched worker with virtual registers, recording any copied scaffolding, machine-function state, memory operands, live-ins and ABI information. Distinguish a complete independent worker from a new body inside a compiler-generated shell.

Freeze an active-time and attempt cap for each activity on the pilot. Stop at the cap or an unsupported restart, report the last useful boundary and continue H/E/I independently. Keep the allocator and inputs explicit. A successful edit establishes only the edit result.

For each route retain intermediate representation, assembly, native worker identity, calls, static operations, stack frame/spills, register classes and explicit versus introduced memory operations, code size, required and optional passes and stage wall/CPU time. Measure native paired performance with class-level results. Compare effect of adding/removing a representative transformation where informative, not another exhaustive sequence search.

### Primary lowering success criterion

Freeze one strong ordinary fully optimised Rust reference per strategy on public inputs. Use that same baseline throughout the semantics-preserving perturbations so a regression in a perturbed Rust build cannot lower the bar. Also time the correspondingly edited H as a paired diagnostic. For changed semantics choose a corresponding full Rust reference under the new contract before scoring.

A frozen representation and recipe qualify on a lineage only if the base and **every applicable primary reserved edit** pass the following tests without intervention.

1. Meet the same behaviour, memory, ABI and resource contract under the registered checks.
2. Preserve every required commitment at its designated stage.
3. Take at most **1.05 times** the reference time on **each** primary workload class at **each** of two placements. Follow Experiment 28's paired rule. At least four of five fresh seed-level median ratios must meet the bound in each cell. Call a cell slower if at least four exceed it. Otherwise leave it unresolved.

An unresolved cell prevents qualification. Publish first-pass rates and failing classes even when no recipe qualifies. Predeclare any confirmatory repeats and retain both sets of results. Report attractive size, build-time or maintenance trade-offs separately. Correspondence coverage is an independent endpoint, with its own claim and assurance requirements.

## 33.5 — Establish machine-code correspondence under equal claims

Freeze one common checker for all arms. Start with Experiments 29–31 and adopt the audited subset from [Experiment 32](experiment-32-vector-semantics.md) where available. Record inherited construction and adaptation separately. If an operation is unsupported, keep the original miss and show any later common extension on every arm in a separate comparison. Report a supported subset alongside the full denominator. A representation cannot earn credit for an evaluator tailored to its output.

Apply the [same group interface](experiment-32-vector-semantics.md#fixed-group-interface) to each representation, including progress, accesses, carry, continuation, vector-lane expression and count. Give all arms identical premises and independently designated regions. On a balanced subset extend from ABI entry through tail and return, including resource invariants. Validate the actual bytes even when the IR has a proof.

### Separate the effect of code shape from the effect of evidence

First compare H, E and I using only the common contract, ABI, linked bytes and common checker. Give equal budgets for automatic recovery and any independent manual assistance. Include M in a separate comparison where available.

Then compare three evidence conditions **within the same linked executable**. Start fresh sessions and withhold the other packets. Hold the logical goal, allowed premises and checker version fixed.

| Condition | Information available | Question |
| --- | --- | --- |
| Recovered | Executable and public materials alone | How much can be recovered from the lowered shape? |
| Automatically preserved | Add generated relationships, virtual-register definitions, extents or compiler location records | Which proposals reduce discovery work once independently validated? |
| Checked lowering certificate | Add a mechanically checked derivation for one declared operation and its bindings | Which correspondence or review obligations can actually be discharged? |

Use a minimal manual equation as a separately charged diagnostic where useful. Confirm any metadata rebuild preserved the relevant code, constants and control flow. If it changed them, keep that result outside the matched comparison. Reject stale assignments, wrong lanes, missing steps, bad bounds, wrong tails and withdrawn caller premises. Include harmless renaming and equivalent encodings. Use native oracles, ABI guards and sampled traces as independent checks.

For the certificate pilot, follow one vector operation and one live relationship through source, flat IR, selected virtual registers, allocation and linked operands. Record at each boundary whether the relationship survives directly, can be derived, must be recovered, or is lost. Identify the first loss and the cost of re-establishing it. Require the certificate to bind the actual emitted effect to its earlier expression under stated assumptions. Check each link or report the exact unchecked gap. If the certificate covers only one operation, award only that scope. Track residual review and the cost of generating certificates even on failures. Bind receipts to the source, contract, assumptions, code, data, tools and evidence.

Use the [review protocol from Experiment 32](experiment-32-vector-semantics.md#audit-and-review). Separate checker preparation, instrumentation and propagation, per-program proof, reconstruction, replay and independent review. Try cached receipts for identical bytes and premises. Charge invalidation and rechecking after changes. Distinguish unsupported instructions, unresolved state, rejected proofs and incorrect candidates. State which claims are proved in Lean, checked by a trusted interpreter or sampled. Identify trust in the decoder, instruction model, lowering and oracle.

## 33.6 — Maintenance and authoring effort

Preselect a modest semantic or caller change, such as reversing odd/even selection or withdrawing an alignment promise, and a separate equivalent representation or compilation change, such as changing a table encoding or virtual register assignment. After freezing first-pass results, apply each independently to the original base. Preserve the same mathematical facts where valid. Require all routes to re-establish the actual contract.

Compare time to implement the change, regenerate or edit artifacts, revalidate machine-code correspondence and regain comparable performance. Track which explicit decisions survive, which annotations or evidence become stale and whether new compiler optimisation or manual intervention is needed. If the assembly/IR version is faster but materially harder to maintain or validate, include that cost. If retaining the emitted representation is unnecessary, regenerate it instead.

Use fresh matched H/E/I sessions for authoring and repair, aiming for three independent blocks where feasible. Give equal specification, initial matched strategy, tools, benchmark access, constraints and active time. Distinguish researcher-construction costs from agents using already available tools. Include IR and proof conversion in cold accounting. A secondary unrestricted optimisation session may test if agents can use the representation for refinement, but do not conflate it with the fixed-strategy lowering study. Include the Rust-with-intrinsics agent baseline under the ordinary full optimising default.

Use the [common cost ledger](experiment-32-vector-semantics.md#common-cost-ledger-for-experiments-32-and-33) for each representation. Isolate route-specific setup before releasing the evaluation cases. Record initial construction, each new implementation and each change separately. Include implementation work, verification, independent review, compilation, checking, failures and repair. Charge shared work once, keep the study audit separate, and show cumulative cold and marginal costs at equal coverage. Identify historical costs that cannot be recovered. Do not add overlapping elapsed intervals.

## 33.7 — Measurement and deliverables

Use existing paired, shuffled warm timings, fresh independent seeds, placement/sibling checks, practical equivalence margins, shifts and class-specific outcomes. Use the registered repeat rule for close results. Include fresh process where meaningful. Measure frontend/normalisation/code generation/linking time separately, cold and cached. Use repeated batches to assess small backend costs and account for process startup. A thinner compiler path with more subprocesses might still build more slowly. Measure the end-to-end build as well.

Retain under `experiments/33-predictable-lowering/` the frozen contracts, matched representation/strategy manifest, toolchain and pipeline traces, small typed fragment/generator if used, explicit implementation commitments and checks, native builds and IR/MIR artifacts, correspondence claims and bindings, cost and verification ledgers, negative controls, maintenance traces, raw timings and reproducible scripts. Publish the following comparisons.

- a representation × middle-end × backend performance and size matrix with unsupported cells explicit,
- first-build commitment and qualification rates by reserved edit, including the worst class and placement,
- the classification of consequential compiler work and the separate inspection, editing and authoring results for Machine IR,
- compilation costs and necessary vs discretionary transformation work,
- per-stage preservation/abstraction checks, remaining hidden decisions and failure cases,
- correspondence effort and coverage at equal scope and assurance, with and without retained evidence on matched bytes,
- cost of creating and maintaining the representation versus the ordinary source workflow.

The desired result is a concrete answer about **which levels of abstraction can be realised predictably, which backend mechanisms are worth automating, and what the representation contributes to verification**. A flat typed form may generate comparable code but be no easier to prove about. An ordinary compiler may already provide enough metadata. A new representation may simply move effort into code generation. Treat these as legitimate outcomes. If even explicit IR requires substantial profitable optimisation, identify its mechanisms rather than equating failure with inability to design a language. If a thin path works, identify the minimal useful abstraction and evidence interface before undertaking general language design.

Report lowering even if correspondence remains unresolved. Revisit the deferred cross-representation proposal only after understanding which mechanisms are useful under these controlled comparisons.
