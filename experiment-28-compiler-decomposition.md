# Experiment 28 — Decomposing the optimising compiler

**Once agents have expressed important optimisation decisions explicitly, which compiler mechanisms still contribute useful work? Can we retain, inspect and independently invoke those mechanisms rather than rely on a fixed optimisation pipeline?**

This replaces the previous [cross-representation proposal](experiment-28-cross-representation.md), which is deferred. [Experiment 26](experiments/26-diversity-density/report.md) found that unrestricted and local agent refinement frequently improved upon bounded automated searches; compiler screening was not a reliable estimator of subsequent refinement potential. [Experiment 27](experiments/27-representation-optimisation/report.md) found that agents could implement substantial structural changes in Rust, LLVM IR and assembly. Rust agents often used architecture intrinsics, while the compiler already made useful vector and machine-level decisions. Neither experiment isolates the incremental contribution of individual compiler transformations after the agent has done its work.

The next step is to separate frontend, middle-end and backend activity using existing LLVM infrastructure. This is about understanding which optimisation mechanisms are worth keeping, making their decisions inspectable and controllable, and determining where those decisions can live as explicit program artefacts. It is **not** primarily an investigation of compilation latency or a commitment to replacing LLVM.

## 28.1 — Questions and hypotheses

1. Does the useful contribution of the LLVM middle-end diminish as implementation choices become explicit in source or IR? Which pass families remain necessary for comparable executable quality?
2. How much of the remaining compiler contribution is machine-independent transformation, and how much is instruction selection, allocation, scheduling or other target-specific work?
3. Can a small, explicitly chosen pipeline replace the standard optimisation pipeline for a given implementation or class of implementations? Does the policy transfer to unseen implementations and workloads?
4. Can agents inspect the input and output of an individual pass, retain its useful outcome in an editable form, or replace it with an explicit transformation? Can they improve or preserve the output of the machine-code backend?
5. Are explicit decisions less sensitive to unrelated, semantically equivalent source changes than decisions discovered by a conventional pipeline?

Do not assume compiler optimisation is obsolete. Prior studies used it in all the main source-based arms. A pass may provide useful canonicalisation without independently speeding up code, enable another pass, or complement an explicit operation. Optimisation quality, ease of expression, robustness and compilation cost are distinct outcomes.

## 28.2 — Reuse the existing implementation histories

Use Rust initially, a pinned target and the separate caller/worker arrangements from Experiments 26 and 27. Keep the same interface, contracts, resource bounds, workload classes, sampled native oracle and target-feature requirements. Prefer existing artefacts before constructing new benchmarks.

Construct a small matched corpus spanning:
- **Vector-heavy:** compaction/grouped permutation and bitmap query/popcount from Experiment 27. Include a scalar starter, compiler-vectorised scalar worker, explicit intrinsics and the available hand-written LLVM IR and assembly. Keep structural discovery (e.g. the bitmap index) separate from scalar versus vector realisation of the same strategy.
- **Memory-heavy:** lookup from Experiment 26, including the initial and refined hash family and direct lookup. Distinguish allocation and layout improvements from backend changes; charge index construction, batch reuse and destruction as before.
- **Control-flow-heavy:** billing/filter aggregation or a second existing worker with material differences in branch structure, loop form or specialisation.

Select early, intermediate and final successful revisions from independent agent histories by a rule set before new ablation timings are inspected. Include structurally different families, at least one slow or unsuccessful seed as well as winners, and same-family refinement trajectories. Do not mistake a change of algorithm for increasing explicitness within one algorithm. Classify the explicit decisions in the source (allocation policy, static specialisation, loop organisation, intrinsic, explicit memory or machine form) without using new performance measurements to label the implementations. Record ancestry and linked-code equivalence.

A practical first corpus is 12–24 representative sources/IR definitions, with a broader archived subset for validation if cheap. Reserve whole trajectories or implementation families and fresh workload regimes before choosing reduced pipelines or pass groupings based on results. Keep the original recorded winners and their compiled versions as references. Assess the same source across configurations as the main paired comparison; use absolute and within-trajectory performance for comparisons of different sources. A pilot may simplify the corpus if the toolchain cannot faithfully reproduce a meaningful boundary.

## 28.3 — Establish replayable compiler boundaries

Use the **same compatible LLVM build** for IR generation, inspection, transformation and native lowering where possible. Rust may use a patched LLVM build; matching only the major version is not necessarily sufficient. Record exact rustc, clang/LLVM tool versions, target triple, CPU/features, data layout, code model, relocation/PIC model, ABI, overflow/debug checks, panic behaviour, linked standard libraries, codegen units, and linker settings. Avoid LTO initially so the caller and worker boundary is controlled. If some toolchain metadata is lost in standalone replay, identify the resulting difference; do not silently substitute a different backend and claim an ablation of the original compiler.

The desired checkpoints are:

| Artefact | Meaning |
| --- | --- |
| A | Rust frontend/MIR lowering into LLVM IR, before the usual LLVM optimisation pipeline |
| B | LLVM IR after chosen middle-end transformations |
| C | Target-specific LLVM Machine IR after instruction selection and before register allocation, or another explicitly identified legal checkpoint |
| D | Machine IR after allocation and selected late machine passes |
| E | Assembly, relocations, linked object and reachable worker code |

Rust documents `-O -C no-prepopulate-passes --emit=llvm-ir` for obtaining LLVM IR without the usual LLVM passes. Keep the frontend/MIR configuration fixed at a normal release setting when obtaining A; this is not IR before *all* Rust optimisations. Capture normal emitted IR and object/assembly for reference. Use a compatible `opt` to inspect and apply explicit pass pipelines, and `llc` for independent native lowering. Check any residual LLVM transformations that rustc runs outside the usual pipeline. Record the actual pass trace, not just the intended flags. Use the [rustc codegen options](https://doc.rust-lang.org/rustc/codegen-options/index.html), [opt](https://llvm.org/docs/CommandGuide/opt.html), [pass manager](https://llvm.org/docs/NewPassManager.html), [debugging LLVM](https://llvm.org/docs/DebuggingLLVM.html) and [LLVM Machine IR reference](https://llvm.org/docs/MIRLangRef.html). Discover which options and pass names the pinned build actually supports.

Before drawing conclusions:
- Compile the ordinary reference and replay its emitted B through the standalone backend with matching target settings.
- Apply the ordinary LLVM optimisation policy to A and compare the resulting B and native code with the normal compilation. The Rust pipeline need not exactly equal standalone LLVM `default<O3>`. Establish the nearest faithful reference and report any remaining differences.
- Reproduce native outputs and caller assumptions at each replayable stage; use exact object hashes when possible and normalised reachable graphs when names/layout differ. Verify IR and machine functions where supported. Retain important differences even when both binaries pass the oracle.
- Confirm that changing the middle-end leaves the backend settings constant and changing the backend leaves the chosen B unchanged. Do not treat `llc -O0` as pure encoding; its required lowering and its allocator/selection pipeline can differ. Identify mandatory legalisation, instruction selection, allocation and ABI operations versus optional optimisations.
- Do not interpret LLVM verifier success or native tests as a proof of functional equivalence; record any trusted metadata/poison/undefined behaviour and target assumptions. Keep user-specified intrinsic preconditions identical between configurations. Do not introduce new alignment, aliasing or overflow promises to gain speed.

If a complete replay cannot be achieved, retain the ordinary reference as a separate baseline and compare internally matched standalone pipelines. Report exactly which boundary is different, and avoid claiming identical rustc pipeline behaviour. Start with one small worker and extend only after replay is understood.

## 28.4 — Middle-end pass group ablation

Use fixed A artefacts and a fixed backend policy. First measure canonical/minimal, conventional, and some targeted combinations. Then decompose the actual normal pipeline.

Suggested initial families (implementations and precise pass membership depend on the pinned LLVM build):

| Family | Examples or purpose |
| --- | --- |
| Canonicalisation | SSA promotion, instruction combining, control-flow simplification, required normal forms |
| Interprocedural | Inlining, specialisation, attribute inference, dead argument elimination |
| Scalar redundancy | GVN, common expressions, dead code/stores, constant propagation |
| Loop structure | Rotation, invariant motion, induction variables, unrolling, unswitching, distribution/fusion where applicable |
| Vector | Loop and SLP vectorisation; distinguish explicit vector input from introducing vectors |
| Memory | Scalar replacement, forwarding, load/store combining, allocation-related opportunities |

Groups are operational categories, not disjoint semantic claims. Some passes belong to more than one category or run repeatedly at several scopes. Record group membership, original order, nested pass managers, pass options, occurrences and dependencies. Choose a baseline canonicalisation policy before performance results; where it is necessary for subsequent passes, account for it instead of labelling it free. Preserve required analyses and legal transformations. LLVM `opt -passes=...`, `--print-passes`, pipeline tracing/printing, IR verification and before/after/changed-IR diagnostics are useful here. `-opt-bisect-limit` can help locate a decision, but disables only participating optional transformations beyond a limit; it is not a general arbitrary subset mechanism.

Run:
1. **Additive:** fixed canonical baseline, add one family at a time, then a small set of plausible combinations.
2. **Subtractive:** start from the recorded full pipeline and remove or disable one family of optional passes, keeping the order of everything else; where a supported flag cannot remove exactly that family, record what it does remove.
3. **Reduced pipeline:** construct a small explicit sequence from the empirical results, evaluate it against the conventional one on development cases, freeze and validate on reserved source trajectories and workloads.
4. **Interactions:** investigate selected pairs (e.g. unroll × vectorise, canonicalise × memory elimination, inlining × scalar simplification) when additive and subtractive results disagree. Use staged replay, not the sum of individual speedups.
5. **Pass-level evidence:** for substantial changes, identify particular pass occurrences and retain their before/after IR, remarks and actual native code. Dedupe identical IR and reachable native workers (retain costs); skip full measurement of identical outputs. For meaningful intermediate states, lower with the same backend to a runnable binary and measure. IR diffs alone are not benefit evidence.

Do not exhaustively enumerate every pass order. Set a bounded budget in the pilot (e.g. initial 8–15 pipelines across the core corpus, followed by targeted interaction/pass-level experiments). Record all failed pipelines, prerequisite failures and variants that produce incorrect or unsupported output. Do not count a pipeline that accidentally eliminates the worker or changes semantics as an improvement. Report required passes separately from profitable optional work.

Questions of interest:
- Does scalar source lose the main gain when vectorisation is removed, while equivalent intrinsic/explicit-vector source retains it?
- Does explicit inlining/specialisation still benefit from other transformations, for example simplifying the now-visible constant bounds?
- Does the middle-end remove expensive high-level abstractions even in agent-optimised code?
- Which transformations remain useful after a human/agent has already made important structural decisions?
- Does a small pipeline deliver within a practical margin (e.g. 5%) of full optimisation on **each** workload class, not just aggregate? Can it outperform the full pipeline without overfitting?

## 28.5 — Backend decomposition and Machine IR

Use a few fixed B inputs: at least a scalar and explicit-vector implementation of the same operation, and a more substantial memory/control-flow worker. Cross minimal/selected/full middle-end outputs with feasible backend alternatives. Hold target/ABI fixed. Compare normal and lower-effort backend settings and, where the installed tools expose them safely, targeted controls affecting instruction selection, register allocation, scheduling, copy/peephole optimisation and late layout. Document which mechanisms change together; avoid claims about isolated benefits from a flag that silently changes an entire pipeline.

Use LLVM's serialised Machine IR for a bounded pilot:
- Dump at useful supported boundaries with `llc -stop-before` or `-stop-after`; inspect virtual-register operations, live ranges, register classes, selection, frame/spill information and scheduling constraints.
- Attempt clean resumption from a compatible checkpoint and compare against uninterrupted object generation. Use `-run-pass` where available for a single machine pass, and verify machine instructions. Record unrepresentable state, version-specific options and failures rather than assuming arbitrary restart is possible.
- Compare pre-/post-allocation instruction counts, spill/reload traffic, stack size, live ranges, moves, instruction forms and schedule. Measure linked executables where replayable. Try recognised backend allocation/scheduling variants on the same input; do not compare a different lowering as if it were only a different allocator.
- For a small worker, supply selected machine instructions with virtual registers and let LLVM allocate and lower them, if supported. In a separate variant use explicit physical registers at a suitable stage and continue the necessary late lowering. Compare with the corresponding complete assembly implementation. Record the executable identity and every assumed register, memory and calling invariant. Treat all manually edited machine code as a new candidate requiring independent checks.

Machine IR is a compiler-internal target-specific representation, not a proposed portable language or a sound typed assembly system. It can reveal useful degrees of control even if it is unattractive as a persistent source format. Do not spend the whole experiment repairing backend serialization: if the pilot cannot reliably replay a checkpoint, report why and continue with matched LLVM IR-to-object and assembly comparisons. The most important question is what the backend contributes, not whether every internal phase is exposed.

## 28.6 — Explicitly recover or retain consequential decisions

Select several concrete cases from 28.4/28.5 (including a vector, memory and control-flow example where feasible). Show an agent the original source, relevant IR diffs and machine-code evidence for changes that matter. Ask it to obtain the same or better executable quality with fewer hidden optimisation steps.

Compare:
- untouched source plus normal pipeline;
- changed source with explicit decisions (e.g. vector operation, inlining, specialisation, loop or layout change) plus minimal/selected pipeline;
- retained or edited IR with the same decision and unchanged backend;
- where meaningful, edited machine IR with only necessary backend work or native assembly;
- a matched source-only agent with ordinary compiler inspection but no newly exposed pass/IR-edit interface.

Also compile the explicit source with the full pipeline, to detect complementarity and interference. When comparing an exact replay of a compiler-emitted IR artifact, allow the straightforward route of storing it; this is a control on how useful replay is, not evidence that agents understood or recreated the decision. Distinguish persistent editable source, retained generated IR, explicit transformation recipe and assembly. Record what needs to be revalidated after a semantic change.

Use small equal active budgets, fresh sessions and the same contract/oracle; repeat a few important contrasts rather than conduct another large generic agent study. Reserve score inputs and nominate using public evidence only. Report compiler/tool control available, failures to express a decision, required normalisation, exact code correspondence where possible, performance, build and reconstruction costs and how much new work was required. Native equality/oracle testing is adequate for this exploratory pass experiment; use a proof only where useful and precise about its scope. Do not require an entire verified compilation chain before measuring.

## 28.7 — Robustness and accounting

Generate a small set of semantically equivalent source/IR perturbations (e.g. extracting a helper, changing equivalent index expressions, reorganising independent computations, introducing or removing a wrapper) with unchanged caller contract, target and explicit optimisation intent. Verify the independent oracle and inspect generated code. Compare full, reduced and explicit routes for decision preservation and performance variability; record which actual decisions changed, including layout. Use a held-out perturbation to test any claimed stability. A source transformation that changes resource use or preconditions is not a pure robustness control.

Keep compiler selection and measurement separate; use paired, shuffled, in-process warmed timing with class-level results, independent seeds, robust practical equivalence margin, native correctness/snapshot/resource checks, and placement/sibling controls where effects are near the margin. Measure fresh process separately where relevant. Same caller, compiler/linker layout controls and identical ABI for the main comparison. Link-time and post-link optimisation can be a bounded follow-up only if the independent-worker result identifies a clear need. Keep class regressions, code size, memory and altered dispatch/preprocessing costs visible.

Record all setup, toolchain/build, pass execution, linking and benchmark costs, analysis and agent effort. Distinguish pass counts, unique intermediate IRs and actually distinct linked workers. Compilation latency is a useful secondary outcome, not the central success metric. Compare ordinary builds too: a reduced pipeline run through extra standalone processes may be much slower even if it does less transformation work. Do not assert a practical build-time saving without measuring the actual workflow.

Use separate development and reserve evaluation. At the end ask whether the selected policies and retained transformations still work on a held-out implementation, not only the cases that informed their design. If not, identify the scope (source pattern, family, target or caller regime). No need to force a single universal reduced pipeline.

## 28.8 — Deliverables and interpretation

Under `experiments/28-compiler-decomposition/` retain:
- protocol, frozen corpus/ancestry, workload and baseline settings;
- exact LLVM/rustc toolchain, pipeline definitions, expanded traces, stage commands, IR/Machine IR artefacts or reproducible manifests and hashes;
- intermediate and final reachable code comparisons, pass-level evidence, explicit implementation variants and failed replays;
- full paired timings, class scores, resource/correctness checks, compile/pass costs and reproduction scripts;
- report with a source-explicitness × middle-end × backend contribution matrix, pass group ablations and interactions, robustness cases and targeted agent results.

For each major effect classify it as: useful required generation, useful optional refinement, enabling normalisation, redundant with explicit source/IR, harmful in this context, or unresolved. Do not infer that a pass is unnecessary globally because it did nothing in a handful of workers. Equally, do not conclude that an entire pipeline is needed because a single mechanism has high value.

The important decision is whether an agent-directed environment could reasonably use existing compiler mechanisms as independently invoked transformations plus a small normalisation/lowering pipeline, and where it should retain explicit implementation artefacts. If full conventional optimisation remains valuable, identify what is doing the work and whether the effect is expressible more directly. If the middle-end is largely redundant for explicit implementations while the backend remains valuable, that is a concrete result motivating more precise control of the backend. If the distinction does not hold, revise the hypothesis.

Revisit the [deferred cross-representation proposal](experiment-28-cross-representation.md) after this experiment, with evidence about which representations and transformations are worth investing in and where reusable correctness arguments would have the most leverage.
