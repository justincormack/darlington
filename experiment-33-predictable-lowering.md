# Experiment 33 — Predictable lowering, explicit abstractions and machine-code correspondence

**Can a deliberately chosen typed representation realise explicit implementation choices with a small predictable normalisation and backend pipeline, while making machine-code correctness easier to establish?**

[Experiment 28](experiments/28-compiler-decomposition/report.md) showed why simply disabling optimisation in Rust is not equivalent to designing a language with minimal optimisation. Explicit AVX2 intrinsics dramatically increased reliance on ordinary LLVM inlining and cleanup because source abstractions survived into the emitted IR. Inlining without cleanup even exceeded a 4 KiB stack bound in two bitmap workers. A short explicit middle-end recipe worked well for some vector implementations. The optimising register allocation path remained very valuable, while choice of allocator within it had relatively small effects. Machine IR could be replayed at selected checkpoints.

[Experiments 29–31](experiments/31-producer-evidence/report.md) then showed that mathematical arguments transfer readily, but connecting them to arbitrary lowered code takes work. Automatic recovery of ordinary state was usually preferable to manually maintaining a map; a few unusual semantic relationships were valuable. This motivates testing both **predictable realisation of abstractions** and **predictable correspondence to concrete code** in a matched representation study.

Do not start by inventing a new general-purpose language or replacing the compiler. Use existing LLVM infrastructure and, if useful, a very small typed source/IR fragment with well-defined lowering. A conventional optimising compiler is the competitive reference. The question is whether a different representation removes the need to *rediscover* implementation decisions, not whether it can simply disable passes.

## 33.1 — Hypotheses and outcomes

1. The expensive contribution of the conventional optimiser to explicit source is partly elimination of implementation abstractions rather than discovery of a better algorithm. A primitive that is explicit in the chosen representation should not need heuristic inlining of a chain of wrappers to become a machine operation.
2. Once those abstractions are absent by construction, a small normalising pipeline plus sensible machine selection, allocation and lowering may deliver comparable performance. Test interactions; don't assume every middle-end transformation is redundant.
3. An explicit representation may retain the relationships needed to validate machine code, or make ordinary recovery simpler. Can it reduce the cost of checking the same correctness claim, compared with unrestricted optimised Rust? Separate the effect of predictable code shape from the effect of extra evidence made available at lowering.
4. Are the guarantees stable under modest changes to the source, target/caller conditions and generated code? Does the marginal benefit justify the representation and lowering infrastructure?

Primary outcomes: performance under matched lowering, and active cost/coverage for establishing the exact same defined correspondence claim. Compilation latency, size, memory use, abstraction overhead, degree of control, and ease of maintenance are secondary but important. Faster compilation alone is not success. Preserve correctness and resource bounds.

## 33.2 — Matched computations and implementation decisions

Reuse existing functions and interfaces, preferably from Experiments 27–31:
- an explicit AVX2 bitmap **scan** using nibble/popcount and modular or width-bounded reductions, with correct short/partial-word paths; do not compare it with an indexed algorithm in the primary matched case;
- packed stable compaction with ordered permutation, counts, modular sum, explicit store extent and permitted output buffer size;
- optionally an adjacent-word transition loop or a scalar memory/control-flow kernel with calls, caller-saved values or a resource invariant. Use one as held-out transfer.

Retain ordinary scalar and fully optimised source as controls. For the main comparisons fix the **same strategy and local operations**: loop structure, block width, arithmetic semantics, permutation/reduction idiom, layout and access widths, materialisation, caller obligations, tails, fallbacks, ABI, target features and observable results. A compiled code sequence may use equivalent target operations; record these changes. Where a change of strategy is necessary in one representation, treat it as a separate exploratory result, not a matched lowering comparison.

Freeze the exact mathematical contract (Lean model where available), independent oracle, input/ownership/alignment bounds, maximum stack/heap and memory effects if applicable. Include genuine short, tail/boundary, sparse/dense, clustered and shifted regimes and an over-reserved or withdrawn caller property where appropriate. Compare whole calls, including preparation, dispatch and return. Avoid choosing only leaf functions where preservation of register state and calls is trivial; include at least one meaningful boundary if the pilot permits.

Use a small core set (e.g. 2–3 tasks with one or two matched strategy lineages each), then a held-out implementation or change. Reuse the existing recorded benchmarks and competitive native workers. Choose before seeing new times. Preserve failed pilots. Include a case where ordinary Rust already lowers directly, so extra representation work may not earn any benefit.

## 33.3 — Construct explicit representations

Use the same semantics and ordinary build interface, and retain readable, reproducible artifacts. Distinguish making an optimisation explicit from reproducing exact compiler output.

| Representation | Implementation |
| --- | --- |
| H · ordinary source | Existing matched Rust source, including architecture intrinsics as appropriate. Compile normally and with selected pipelines as controls. |
| E · explicit source abstraction realisation | Equivalent Rust/C or a small typed source fragment with explicit static expansion/specialisation and direct scalar/vector primitives; no unintended wrapper calls or runtime policy arguments. |
| I · flat typed LLVM IR | Independently express operations, control flow, memory and vector data directly, with the same strategy. No hidden high-level object/cursor/wrapper machinery. |
| M · selected Machine IR | Express the relevant machine instructions with virtual registers and explicit control flow, memory operands, register classes and ABI constraints. Delegate register allocation and necessary late lowering. |
| A · assembly control | Existing or matched hand-written assembly, with explicit registers and instructions. Used to assess what is gained/lost by removing the remaining automatic work. |

The core is H/I/M; E is a small experiment in how to obtain the useful flat representation from source, not a requirement to create a new language. Do not compare an idiomatic source scalar loop with an entirely different hand-optimised algorithm and attribute the difference to lowering. Use the same operation-level idiom, and record residual shape differences. Where possible include both an independently written I/M and conventional emitted IR frozen at the corresponding stage. The latter is a replay control, not evidence that the explicit source is easy to write.

### E: zero cost by construction versus optimiser-dependent abstractions

Choose a few patterns actually implicated by Experiment 28 (vector intrinsic wrappers, static control or conversion, repeated small helper, aggregate temporaries). Specify which abstractions are compile-time-only, which should expand into direct operations, which are erased proof/type information, and which genuinely require a runtime operation or call. Existing Rust attributes, static generation, or direct LLVM/Clang vector primitives may be enough; record the actual semantics of each. A hint such as inline metadata is not an unconditional guarantee.

If using a tiny typed representation, use a bounded grammar: fixed-width scalar/vector values; named values or virtual registers; explicit lane and memory operations; control flow; typed function interfaces; optional symbolic extents/alignment and simple predicates; static parameters and compile-time-only expansion. Lower direct operations predictably to a flat representation. Reject unsupported cases or say what runtime work is introduced. No heuristic search during normalisation. Keep it independently buildable and inspectable; prefer a small generator over a new compiler ecosystem. Charge authoring of the grammar, checker, lowering, failed attempts and toolchain adaptations; if a static abstraction duplicates code excessively, record size and compilation costs.

Establish concrete post-lowering checks for important commitments (e.g. no helper call in hot loop, expected vector operation shape, no unexpected stack object, constant specialisation). Distinguish checks on actual output from source-level assertions. If a requested decision cannot be preserved, report failure rather than relying on full optimisation to silently recover it. Keep any semantic model and its relation to executable definitions explicit.

## 33.4 — Replay and separate middle-end from backend

Re-use Experiment 28's pinned compatible rustc/LLVM tools, target, CPU features, data layout, panic/overflow/debug configuration, ABI, relocations, linker/worker interface and independent caller. Reproduce the ordinary reference and its standalone IR/backend replay; the prior final hash failure is a reminder that an expanded pipeline may not reproduce the real compiler. Verify IR and machine state through supported tools, record exact hashes, reachable graphs, actual pass sequences and deviations. A different LLVM fork/version must not be treated as a change of representation alone. Preserve original strong full-compiler reference even when equivalent standalone replay cannot be obtained.

Use the minimal and short inline+cleanup/selected pipelines from Experiment 28 as controls, then customise only after characterising the core. For fixed H/E/I input compare:
- the smallest valid/defined normalisation and necessary lowering;
- selected small canonicalisation/inlining/cleanup pipeline (only as applicable);
- conventional full middle-end;
- fixed optimising backend for the primary middle-end comparisons.

On fixed B (post-middle-end) IR, then vary backend path with identical target/ABI. Compare normal optimising register-allocation path with lower effort or a small selection of supported allocator/late-pass controls. Account for bundled coalescing, scheduling, rewriting, block placement and legalisation rather than naming all benefit register allocation. Never remove mandatory ABI/selection/encoding operations. Compare machine code generated from virtual-register MIR with an equivalent physical-register version and assembly if the tools allow, and with ordinary compiled output.

Use `llc -stop-before`/`-stop-after`, `-run-pass` and resumable checkpoints as available; validate the pinned build's actual supported restart semantics. Reproduce unchanged objects as a control. MIR carries version/target-specific state; a failed restart is a result. Do not silently use a different allocator or input IR. If the tool does not permit reliable source-like MIR authoring, keep the machine-level pilot bounded and report which boundary could be useful instead. The experiment need not develop another machine code generator.

For each route retain intermediate representation, assembly, native worker identity, calls, static operations, stack frame/spills, register classes and explicit versus introduced memory operations, code size, required and optional passes and stage wall/CPU time. Measure native paired performance with class-level results. Compare effect of adding/removing a representative transformation where informative, not another exhaustive sequence search.

### Primary lowering success criterion

A candidate is competitive if it satisfies the same behaviour/resource contract and achieves within a predeclared practical margin (e.g. 5%) of the strong ordinary reference on each primary workload class, or achieves a materially better trade-off explicitly reported. Check if the intended implementation shape survives lowering and whether remaining middle-end work is genuinely needed for performance, is normalisation required by representation, or is unnecessary discovery. Include cases where full optimisation improves or harms an explicit implementation. A smaller pass count is not a proxy for a faster or smaller executable.

## 33.5 — Establish machine-code correspondence under equal claims

Use the existing symbolic validation and Lean model from Experiments 29–31 as the starting mechanism. Do not depend on completion of Experiment 32. If some vector effects remain unsupported, use a common subset or a bounded extension measured once and applied equally to all arms; report unknowns outside coverage. If Experiment 32 later provides stronger semantics, repeat a small comparison separately. No representation wins simply because it is the only one for which the evaluator has a tailored checker.

For each matched executable require the same substantive claim. Primary: the complete local iteration/block effect and relation between logical progress and physical state, including valid reads/writes, carry, continuation, vector-lane expression and count. On a balanced subset extend from ABI entry through tail and return, including resource invariants. Use assumptions identical across representations. A local proof does not imply the complete function; a correct IR theorem does not itself prove the output object. Validate the actual bytes and premises.

Separate three sources of correspondence evidence:
- **Recovered:** common automatic decoder/state reconstruction plus independent manual assistance if needed, starting with ABI, specification and linked bytes.
- **Automatically preserved:** candidate logical facts/bindings generated by the typed source/IR lowering or existing compiler metadata, with no manual per-register annotations. Retain type/extent/alignment properties and logical induction/virtual-register definitions that genuinely survive, and distinguish what must be reconstructed after allocation or instruction combining.
- **Manually supplied:** optional small explicit equations for meaningful facts not preserved automatically, with cost charged and validated from incoming states.

Use a two-part comparison:

1. Across H/I/M (and E if available), hold the checker, contract, scope and time budgets fixed; first use the recovered route with no producer facts. Measure whether the implementation shape itself makes correspondence cheaper or more reliable.
2. Within the **same linked executable**, vary access to automatically preserved facts vs no facts (and a matched minimal manual sidecar where useful). Verify that adding metadata does not change the machine code or else account for the difference. A correct symbolic fact is only a proposal until validated against entry/transition/exit. This isolates information preservation from differences in code shape.

If feasible, demonstrate how a logical value remains related to a virtual register at a pre-allocation checkpoint and recover/rebind its physical value in the emitted code. Use existing debug/location records as candidate sources, not trusted guarantees. Audit any mapping from lowering. Bind each accepted argument to exact source/model, code/data identities, tool and assumptions; test stale facts after changed allocation/code, wrong lane, tail, store bounds, or caller condition. Include valid unfamiliar lowerings as positive controls. The native oracle, ABI guards and sampled trace evidence complement rather than replace semantic checking.

Charge checker/model preparation, automatic evidence instrumentation/propagation, per-program proof and analysis, manual reconstruction, receipt replay and independent review separately; same accounting and assurance as Experiment 32. Avoid claiming review savings from a less audited or weaker claim. Show actual preparation and marginal costs with inherited infrastructure separately. For exact repeated bytes and identical premises try cached receipts before manual work; charge invalidation/check after any real change. Keep unsupported instructions, unresolved state, rejected proofs and incorrect candidates separate. State whether claims are proved in Lean, checked by a trusted interpreter, or sampled; list the decoder, instruction semantics, compiler/lowering and oracle trust boundaries. Do not claim a verified compiler or machine code simply by construction.

## 33.6 — Maintenance and authoring effort

For the core matched lineages introduce a modest semantic or caller change and a separate equivalent representation/compilation change. Examples: odd/even selection, lane/table encoding, partial-tail contract, alignment no longer promised, moving a helper across a call boundary, changing virtual register assignment, or one different target feature with equivalent fallback. Choose before record review. Preserve the same mathematical facts where valid. Require all routes to re-establish the actual contract.

Compare time to implement the change, regenerate or edit artifacts, revalidate machine-code correspondence and regain comparable performance. Track which explicit decisions survive, which annotations or evidence become stale and whether new compiler optimisation or manual intervention is needed. If the assembly/IR version is faster but materially harder to maintain or validate, include that cost. If retaining the emitted representation is unnecessary, regenerate it instead.

Use a small fresh-agent matched comparison for authoring/repair (e.g. three independent blocks per primary representation pair, if feasible). Give equal specification, initial matched strategy, tools, benchmark access, constraints and active time. Distinguish researcher-construction costs from agents using already available tools; no free IR or proof conversion in cold accounting. A secondary unrestricted optimisation session may test if agents can use the representation for refinement, but do not conflate it with the fixed-strategy lowering study. Keep the strong Rust-with-intrinsics agent baseline; unlike Experiment 28's agent trials, run at least one ordinary full optimising default rather than only a restricted pipeline.

## 33.7 — Measurement and deliverables

Use existing paired, shuffled warm timings, fresh independent seeds, placement/sibling checks, practical equivalence margins, shifts and class-specific outcomes; repeat close results and keep unresolved rankings. Include fresh process where meaningful. Measure frontend/normalisation/code generation/linking time separately, cold and cached; use repeated batches to assess small backend costs and account for process startup. A thinner compiler path with more subprocesses might still build more slowly. This is a measured property, not the hypothesis itself.

Retain under `experiments/33-predictable-lowering/` the frozen contracts, matched representation/strategy manifest, toolchain and pipeline traces, small typed fragment/generator if used, explicit implementation commitments and checks, native builds and IR/MIR artifacts, correspondence claims and bindings, cost and verification ledgers, negative controls, maintenance traces, raw timings and reproducible scripts. Include:
- a representation × middle-end × backend performance/size matrix;
- compilation costs and necessary vs discretionary transformation work;
- per-stage preservation/abstraction checks, remaining hidden decisions and failure cases;
- correspondence effort and coverage at equal scope and assurance, with and without retained evidence on matched bytes;
- cost of creating and maintaining the representation versus the ordinary source workflow.

The desired result is a concrete answer about **which levels of abstraction can be realised predictably, which backend mechanisms are worth automating, and what the representation contributes to verification**. A flat typed form may generate comparable code but be no easier to prove about; an ordinary compiler may already provide enough metadata; a new representation may simply move effort into code generation. Treat these as legitimate outcomes. If even explicit IR requires substantial profitable optimisation, identify its mechanisms rather than equating failure with inability to design a language. If a thin path works, identify the minimal useful abstraction and evidence interface before undertaking general language design.

Run independently of [Experiment 32](experiment-32-vector-semantics.md). Revisit the deferred cross-representation proposal only after understanding which mechanisms are useful under these controlled comparisons.
