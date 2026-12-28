# Experiment 36 — The economics of portability

**Is it better to retain a portable, explicitly optimised implementation, or to maintain separate machine-specific implementations connected by a shared verified specification?**

[Experiment 35](experiments/35-verified-low-level-evolution/report.md) found that assembly was competitive to maintain through a bounded arithmetic-library evolution sequence. The two arms had comparable complete-client performance. Much of the unexpectedly expensive verification work was addressed by changing the verifier's representation rather than the implementation language. A complete retained refinement accelerated initial theorem recovery but did not clearly pay back its construction or reduce later repair costs relative to local helper contracts.

This only tested one architecture and a small, fixed-width library. Portability may be a much stronger reason to retain a low-level language than convenience of writing or maintaining individual routines. Conversely, agents may make independent native implementations cheap enough that sharing the implementation is less important than sharing its semantics and correctness arguments.

[Doppio](https://leanprover.github.io/doppio/) is a useful example of shared Lean models and explicit native implementations. Its proposed Arm64 port raises the same question about portability of the proof layers. We want to investigate this empirically, not reproduce the checker.

## 36.1 — Questions and hypotheses

Distinguish four kinds of portability:

- **Semantic portability:** one mathematical specification and stable interface, including memory, error and resource obligations.
- **Implementation portability:** the same optimised source or IR can be lowered to both machines without rewriting it.
- **Performance portability:** useful implementation decisions survive lowering, or can be refined for each machine at low cost.
- **Evidence portability:** mathematical proofs, algorithmic models, invariants, transformation evidence and selected performance discoveries can be reused without silently reusing machine-specific assumptions.

The competing hypotheses:

1. A shared machine-oriented representation captures most useful optimisation decisions, with thin target-dependent lowering sufficient to produce good code on both machines.
2. Independently written assembly with shared Lean properties can be as economical as a portable implementation once initial porting, verification and repeated maintenance are all counted. It may allow architecture-specific opportunities without complicating a common representation.
3. Much of the useful optimisation knowledge and correctness evidence transfers even if the machine implementation does not. Shared mathematical and representation properties might be more valuable than sharing the exact algorithm or executable source.
4. Some portability benefits of conventional source and its compiler come from cheap routine target adaptation rather than expensive optimisation discovery. A portable IR with explicit operations might capture that benefit with less hidden work.

Primary outcomes: cost to deliver the same behaviour on both targets at comparable assurance; best accepted per-target performance and resource use at equal cumulative effort; and recurring maintenance cost after both ports exist. Separate fixed infrastructure cost, initial porting cost and marginal cost over successive changes. Do not treat portability as a binary feature, compare absolute timing across unlike machines, or assume that more reuse is necessarily better.

## 36.2 — Test computation and targets

Reuse the [Experiment 35 library, proof layers and harness](experiments/35-verified-low-level-evolution/library/baseline.md) as the initial matched case. Its two-word modular operations, multiply-add, polynomial client, error policy and exact-alias caller are a cheap porting control.

Then introduce a real variable-trip carry loop and a composed client. Use unsigned little-endian 64-bit limbs in caller-owned buffers, with logical length distinct from capacity, a specified canonical zero, exact arithmetic and explicit capacity/error semantics (the existing two-word library remains modular; do not confuse these contracts). Include comparison, variable-length addition, normalisation and at least one client that uses multiple operations, allocates from provided scratch, or reuses an output. Include subtraction or multiply-add if the pilot permits. Prefer a small genuine library over disconnected kernels or implementing a full bignum package.

Addition must cover variable trip counts, pointer progress, carry propagation, unequal lengths and a tail, rather than enumerating fixed limb counts. Specify which memory may be read/written, exact-alias and disjoint cases, store-free errors, frame conditions, and termination on all valid calls. If prechecking a capacity failure or using scratch requires work, count it in the complete request. Document excluded partial overlaps. Freeze a common ABI-facing harness and mathematical oracle. Internal encodings, scratch layouts, loop forms and scheduling are choices of each implementation.

Choose common, accessible 64-bit little-endian Linux targets:

- AMD64 (x86-64, SysV).
- Arm64 (AArch64, AAPCS64).

Pin toolchains, ABI, CPU models, compiler target triples and available ISA features. Start with a conservative supported feature set on each target; explicitly selected features and tuned versions are a separate refinement. Use common data distributions: dense random limbs, small values, zero/sparse words, adversarial carry chains, short and long operands, mixed lengths, and composed requests. Freeze held-out distributions and task packets before the scored work.

**Native hardware gate.** Obtain native access to both architectures before scoring performance. Cross-assembly, disassembly, symbolic checks and emulation are useful for correctness and porting feasibility; emulated timing is not evidence of native performance. If only one physical target is available, complete the correctness/porting study and mark the other performance outcomes pending, rather than use QEMU as a performance proxy.

Report speedups or ratios against a frozen baseline on each machine and workload separately. Do not infer a language effect from unequal CPUs. Use interleaved repeated trials, multiple controlled code placements where practical (Experiment 35 saw material placement effects), fixed affinity and disclosed cache/feature/frequency assumptions. Measure complete requests as well as isolated routines, code size, memory use, allocation and dispatch costs.

## 36.3 — Comparison environments

| Arm | Retained implementation | Code generation |
| --- | --- | --- |
| A | Rust with explicit source-level choices and shared Lean specification | Conventional rustc/LLVM |
| B | Explicit portable LLVM IR | Minimal realisation pipeline plus backend; full optimisation as diagnostic/control |
| C | Cranelift IR (CLIF) | Cranelift with measured optimisation settings and native instruction selection/allocation |
| D | Independent AMD64 and Arm64 assembly with a shared Lean specification, properties and useful intermediate models | Assembly/linking, no required central optimising compiler |

A and D are the primary practical comparison. B and C test whether a portable machine-oriented representation provides an attractive middle ground. Pilot them before committing to the full evolution sequence. Use a matched conventional compiler as a control on each target, not as the mandated optimisation oracle.

LLVM's [IR](https://llvm.org/docs/LangRef.html) has explicit arithmetic/overflow, vector and memory semantics. [Cranelift IR](https://github.com/bytecodealliance/wasmtime/blob/main/cranelift/docs/ir.md) and its [instruction builder](https://docs.rs/cranelift-codegen/latest/cranelift_codegen/ir/trait.InstBuilder.html) expose machine-oriented operations including carry-aware addition, and Cranelift supports both target architectures. Inspect actual lowering rather than assume the desired instructions result. [QBE](https://c9x.me/compile/) and portable C with compiler builtins are optional small diagnostic controls if they can answer a specific lowering question without multiplying the full study.

In B/C, permit thin wrappers for target data layout, ABI, feature selection and object generation. Keep the portable worker identical when possible. Charge any architecture-dependent intrinsics, duplicated code, specialisations and lowering scripts. Do not call a representation portable merely because it can embed two different assembly implementations. Report which code is genuinely shared and which is selected or regenerated per target. Do not build a new general-purpose language or allocator.

All arms may retain and improve verified models, facts and contracts; none is required to maintain an entire duplicate algorithmic implementation if a smaller proof interface works. D may retain both implementations independently, use shared macro/template code when helpful, or explicitly derive one from the other. Log these choices. Permit target-aware refinements in all arms under the same effort budget, including narrow target-specific overrides. Measure the unmodified portable version first; retain it as a control.

### A small lowering diagnostic

Before the full comparison, take explicit semantic operations needed by the library: carry-in/carry-out addition, wide multiplication or high-half multiplication, leading-zero/length operations, and a short loop with memory loads and stores. Compare direct assembly, LLVM IR, CLIF and optionally C/Rust primitives on both architectures. Inspect generated code and rule out incidental wrapper work or abstraction overhead as in Experiments 28 and 33.

Record where the backend directly maps an operation, needs local normalisation, needs broader optimisation, spills, materialises flags or carry unnecessarily, or cannot express the desired semantics efficiently. Different instruction sets have different flag and addressing semantics. Do not require identical instruction counts across architectures. If a portable operation has no efficient equivalent, record that as an informative limit, not a reason to hide a target-specific implementation.

## 36.4 — Shared proofs and machine correspondence

The mathematical library should be common across all arms and both targets wherever the claims are actually architecture-independent. Separate:

1. Public mathematical semantics and interface contract.
2. Reusable properties (carry and borrow identities, encoding, prefix and suffix properties, bounds, alias conditions).
3. Algorithmic and representation invariants, including a variable-trip loop invariant.
4. Mapping from those abstract states to the concrete registers, flags, addresses, scratch and memory of an implementation.
5. Instruction semantics, ABI, control flow, linked byte correspondence and environmental assumptions.

Do not force both assembly implementations to use identical algorithmic models or loop invariants. It may be economical to share a coarse contract and mathematical facts but retain separate intermediate models. Record at each milestone what is reused unchanged, instantiated, adapted, proved anew or manually reviewed. Count construction, migration, repair, verification service calls and rechecking separately.

**Verification pilot.** First carry forward a bounded routine from Experiment 35 on x86 and establish the analogous complete routine check on Arm64. Investigate existing ISA semantics/decoders, symbolic execution or proof tooling; pin and document their actual coverage and trust. Do not assume an available x86 verifier extends to Arm64, nor build a processor semantics from scratch. Use genuine instructions, addresses, calls/returns and memory/frame contracts as appropriate. Bind claims to the exact executed bytes where feasible. Test deliberately wrong carry, wrong branch/target, out-of-bounds access and ABI clobber on both targets; check that the relevant evidence rejects them.

Then establish a variable-trip carry-loop proof on at least AMD64 and attempt the corresponding Arm64 proof. Use induction or a checked loop invariant/summary relating each machine iteration and final tail to the mathematical contract. A bounded unroll or testing a few lengths is not evidence of an unbounded loop theorem. Clearly state the actual range, termination, arithmetic, memory and ABI obligations established, and how the invariant is connected to machine code. Record the cost of adding the second machine model and verifier independent of the cost of porting the computation.

Maintain the assurance matrix of Experiment 35: native oracle tests, checked mathematical model, checked source or instruction semantics, and correspondence to the actual bytes, with explicit trust in any solver, parser, ABI/loader model or reviewed formula bridge. Distinguish a solver-backed check from a wholly Lean-kernel-checked translation proof. Compare outcomes at the strongest common assurance boundary and report stronger evidence separately. If one machine/toolchain lacks support, do not silently weaken its contract or count portability of the proof as established. A native-tested port is still a useful partial result.

### Small matched correspondence study

Integrate the suggested follow-up from Experiment 35, but keep it a separate matched sub-study so its costs are not mistaken for architecture effects.

For the real carry loop, freeze an implementation and an arithmetic/loop invariant. Compare fresh maintainers receiving (i) that invariant and the machine semantics/checker and (ii) the same plus a concrete register/flag/address-to-model mapping. Both must independently establish the same correspondence. Charge the mapping's construction. After an equivalent implementation change (e.g. unrolling or register/pointer reassignment), test how easily each updates its evidence. Where feasible repeat this on the other architecture or transfer the abstract invariant with its source-machine mapping and measure what can be reused. Do not give credit for a mapping that is asserted but not checked.

This addresses whether the right unit of portability is an invariant, a small state-correspondence description, a reusable verified lowering or a complete algorithmic model.

## 36.5 — Stage one: initial development and porting

Start all routes on AMD64. Reuse the existing baseline and upstream proof artifacts as common inherited evidence, recording their original cost if known and distinguishing reuse from new work. Give arms the same contract and representative workload. Establish a tested and checked baseline, then a first explicit optimisation/refinement if worthwhile. Freeze those versions, the held-out workloads and the per-route starting evidence before opening the second-target task.

Then introduce Arm64. Workers can read their own AMD64 implementation, proof artifacts, explanations and relevant measurements, but not other arms' solutions. All know the common API; the first optimisation task should not target an undisclosed CPU. For portable arms, first lower the unchanged worker to the new target and measure it (including any required ABI/layout changes). For D, allow the agent to translate or rewrite the AMD64 implementation against the shared specification. Preserve the first accepted port before subsequent tuning. Give all arms a matched refinement budget for the new target.

Measure porting effort, verification effort, first-port performance, benefit from further target-specific refinement, and the fraction of useful implementation decisions retained. Attribute unchanged shared source versus functionality reimplemented, regenerated or separately tuned. Compare both initial and refined performance against native conventional baselines on each target. Record target-specific code and proof dependencies rather than count LOC as the main outcome. A portable version may have no visible code edits but still require nontrivial machine-code checks.

If practical, replicate an important port in the reverse direction (Arm64 to AMD64) or counterbalance direction across paired runs. At minimum repeat an independent port or matched change, so the outcome is not solely a consequence of the original ISA. Distinguish an implementation language effect from existing compiler/verifier maturity and worker experience.

## 36.6 — Stage two: continuing development on both targets

Once both ports are available, test recurring costs, not just the attractive one-off porting case. Freeze a sequence of development and improvement tasks inspired by the following, tailoring it to the pilot before scoring. Reveal one packet at a time; reserve independent workloads and final tests.

| Round | Change | Main question |
| --- | --- | --- |
| 1 | Add an operation or extend valid input lengths | Can new functionality be delivered on both architectures cheaply? |
| 2 | Find an algorithmic or data representation improvement on one target under a changed workload | Does the improvement transfer as a shared implementation, or as semantic knowledge? |
| 3 | Refine a hot routine on one architecture, e.g. carry scheduling, unrolling, wide multiplication or vector usage where relevant | Can the portable representation express the refinement without harming the other target? Is independent assembly easier? |
| 4 | Change the internal representation or boundary between routines | Do shared types/contracts help or constrain either implementation? Which verification layers change? |
| 5 | Change a caller's memory/alias/capacity requirement | Does evidence remain local? What prevents the two implementations from diverging? |

Make the first two mandatory delivery tasks and the performance-focused rounds exploratory: retaining the previous code is valid if no substantial improvement is found, and declining to port an optimisation may be the correct decision. Include a genuinely nontrivial representation or interface change, rather than merely a private round-trip conversion as in Experiment 35. If both branches have different internal models, require the same external contracts. Include a workload where a legal optimisation is not profitable and/or an explicit precondition stops holding. Test both target-specific and shared versions after each step, including old workloads.

Permit portable arms to retain target-specific overrides if useful; that is a legitimate hybrid strategy, not a failure. Measure their extra complexity and maintenance. Similarly, permit D to generalise useful repeated native code into a small shared template; measure its cost rather than requiring duplication. Keep enough provenance to see which strategy was actually chosen and its consequence.

Independent agents, common model and reasoning settings, comparable budgets and equivalent access to profiling, compiler output and proof tools. Use fresh sessions for selected port/repair replications, avoiding cross-arm contamination. Track total time and aggregate agent effort separately if work overlaps. Label missing proof, failed delivery and abandoned optimisation distinctly. No unverified or slower candidate gets credit for future speculative repairs.

## 36.7 — Cross-architecture transfer of optimisation knowledge

Use one or two opportunities discovered during the pilot or independent target-specific exploration, not only a hand-selected winning optimisation. Include at least one semantic strategy likely to transfer (e.g. a sparse-limb shortcut or avoiding repeated normalisation) and a local machine strategy that might not (e.g. an instruction schedule or unroll/flag choice). Confirm legality and measure benefit independently on the destination before scoring. Do not assume source-target success implies destination success.

On a frozen destination implementation, give fresh maintainers matched tasks under the following evidence conditions, holding their base destination code, available verifier and effort caps fixed:

- No prior optimisation discovery (ordinary baseline, API and destination profile).
- Source-target optimised code/diff and ordinary context.
- Same plus a concise explanation of the intervention, its applicability and workload measurements.
- Same plus reusable checked semantic property or proof of the transformation where available.

Record the incremental cost of producing each artifact. A proof about source-machine instructions is not a proof of the destination implementation. Where available, add a small comparison with an explicit portable IR implementation as the transferable artifact (or use the measured B/C port as a descriptive comparison; do not equate different inputs to a matched evidence test).

Test the ability to adapt, reject, or refine the idea rather than merely copy the change. Compare destination performance, verified success, time, invalid candidates and recovery of preconditions, including cases where rejecting the proposed idea is optimal. Use held-out workloads and ideally one fresh related routine or caller, not solely the example on which the knowledge was generated. Report which information actually transfers and the cost of collecting and maintaining it.

## 36.8 — Cost, scope and decision criteria

Before running, register fixed pilot and total budgets, common per-task caps, required delivery/assurance, target hosts and material performance margins based on measurement variation. Suggested first pass: a bounded pilot at a few agent-hours total, a full study capped at a further working day of aggregate agent effort (adjust to tool and hardware access before scoring), with at least one paired trajectory per viable arm and independent replications of the most consequential comparisons. The study is modular: prioritise matched A/D and the shared Lean/assembly proof boundary, then B/C lowering and porting, then repeated evolution and evidence transfer where feasible. Prefer shrinking the number of secondary cases to abandoning the core cross-target comparison. Report failures/partial stages honestly rather than spend the whole budget building tooling.

Report marginal and cumulative costs for shared infrastructure, per-target machine support, baseline construction, porting, refinement, proof establishment and repair, repeated code generation/linking, verification replay and coordination of multiple artifacts. Track the actual amount of agent work and tool waiting separately as far as available. Measure accepted functionality on both targets at fixed budget and cost at fixed delivery, plus per-target performance Pareto frontiers at comparable assurance. Averages over two architectures must not conceal a large regression on one. Explicitly track joint deployment size if relevant, but do not sum code for two architectures as a single executable cost.

A useful rough cost model is:

    total cost = shared setup
               + per-target setup and port
               + sum over changes (shared work + per-target adaptation + revalidation)

Use observed components and uncertainty to estimate when shared representation or independent implementations might amortise, not to extrapolate a universal crossover point from two small trajectories. Count proof and performance maintenance separately; a portable source edit can invalidate both native correspondence proofs. Compare the incremental cost of adding one target and then the marginal cost of maintaining two. Include inherited infrastructure and the counterfactual cost of constructing it, where known.

Questions to answer:

1. Is two-architecture assembly with shared Lean contracts competitive with a portable implementation for ongoing development, at comparable assurance and performance?
2. How much of the algorithmic proof and representation knowledge actually transfers? Which machine-state evidence is expensive to rebuild?
3. Can LLVM IR or CLIF preserve explicit optimisation choices without a heavy discovery pipeline? Where do the portable operations stop being sufficient?
4. Is a shared implementation, independent native code, or a hybrid with local per-target overrides the most economical observed strategy?
5. Is an abstract invariant, state mapping, semantic transformation or optimised source the useful portable artifact? Does retained evidence improve transfer enough to justify retaining it?
6. What work is explained by current infrastructure/toolchain maturity, rather than an inherent property of the representation? What would justify investing in a typed low-level language or verified thin lowerer?

## 36.9 — Deliverables

Put the work in `experiments/36-portability/`. Preserve a preregistration, pilot, target/toolchain manifests, shared specifications, native implementations and source/IR versions, proof/assurance matrices, workload/benchmark scripts, port and evolution checkpoints, evidence packs, independent evaluations and the per-task effort ledger. Record exact source, IR, object and executable identities; proof replay must identify the target and artifacts covered. Include failed ports and unsupported instructions, not just successful variants. Store the report and update the README when the study is complete.

The goal is not to prove that assembly should replace portable languages. It is to determine whether portability needs to be a property of the implementation language, or whether agents and shared machine-checked semantics can provide it more economically at the level of the development environment.
