# Experiment 28 — Decomposing the optimising compiler

**Once agents have expressed important optimisation decisions explicitly, which compiler mechanisms still contribute useful work? Can we retain, inspect and independently invoke those mechanisms rather than rely on a fixed optimisation pipeline?**

This replaces the previous [cross-representation proposal](experiment-28-cross-representation.md), which is deferred. [Experiment 26](experiments/26-diversity-density/report.md) found that unrestricted and local agent refinement frequently improved upon bounded automated searches. Compiler screening was not a reliable estimator of subsequent refinement potential. [Experiment 27](experiments/27-representation-optimisation/report.md) found that agents could implement substantial structural changes in Rust, LLVM IR and assembly. Rust agents often used architecture intrinsics, while the compiler already made useful vector and machine-level decisions. Neither experiment isolates the incremental contribution of individual compiler transformations after the agent has done its work.

Hold the Rust frontend configuration fixed and inspect what it has already established. Vary the LLVM middle-end and backend separately. The aim is to learn which mechanisms are worth keeping, which decisions agents can inspect and control, and where to retain those decisions. Compilation latency is secondary.

## 28.1 — Questions and hypotheses

1. Does the useful contribution of the LLVM middle-end diminish as implementation choices become explicit in source or IR? Which pass families remain necessary for comparable executable quality?
2. How much of the remaining compiler contribution is machine-independent transformation, and how much is instruction selection, allocation, scheduling or other target-specific work?
3. Can a small, explicitly chosen pipeline replace the standard optimisation pipeline for a given implementation or class of implementations? Does the policy transfer to unseen implementations and workloads?
4. Does seeing individual pass decisions help agents improve source? What further benefit comes from controlling the pipeline and editing intermediate representations?
5. Are explicit decisions less sensitive to unrelated, semantically equivalent source changes than decisions discovered by a conventional pipeline?

Do not assume compiler optimisation is obsolete. Prior studies used it in all the main source-based arms. A pass may provide useful canonicalisation without independently speeding up code, enable another pass, or complement an explicit operation. Optimisation quality, ease of expression, robustness and compilation cost are distinct outcomes.

### Primary result — interaction between implementation and compiler effort

For each matched algorithm and workload, measure whole-request time in the following matrix. Keep the backend fixed. The minimal pipeline is the predeclared baseline in 28.4. Full is the replayable conventional pipeline established in 28.3. Reduced is selected on development data.

| Implementation of the same strategy | Minimal middle-end | Reduced middle-end | Full middle-end |
| --- | --- | --- | --- |
| Original scalar | Measure | Measure | Measure |
| Agent-refined scalar | Measure | Measure | Measure |
| Explicit vector or specialised source | Measure | Measure | Measure |
| Hand-written LLVM IR | Measure | Measure | Measure |

For each implementation compute the paired time ratio **minimal / full**. The primary interaction is that ratio for the more explicit implementation divided by the ratio for its matched original. For example, if the original costs 1.50× under minimal and the explicit version costs 1.05×, the interaction is 0.70. Report all four absolute times too. An implementation that is slow under both pipelines can appear insensitive to compiler effort.

- **Substitution** means the full pipeline's relative benefit shrinks materially as decisions become explicit.
- **Complementarity** means its benefit grows materially.
- **Independence** means the relative benefit stays within the frozen equivalence margin across the pair.

Report cases where full optimisation hurts separately. Leave uncertain effects unresolved. For the reduced / full interaction, apply the same frozen reduced pipeline to both members. Report individually tuned pipelines separately. On the smaller backend cohort use lower-effort / normal backend with each input IR held fixed. Compare matched pairs within each trajectory. Keep algorithm changes, unmatched implementations and complete assembly as separate comparisons. Mark missing cells and retain failed attempts.

## 28.2 — Reuse the existing implementation histories

Use Rust initially, a pinned target and the separate caller/worker arrangements from Experiments 26 and 27. Keep the same interface, contracts, resource bounds, workload classes, sampled native oracle and target-feature requirements. Prefer existing artefacts before constructing new benchmarks.

Construct a small matched corpus across three kinds of work.

- **Vector-heavy.** Use compaction and bitmap queries from Experiment 27. Include scalar starters, explicit intrinsics and the available hand-written LLVM IR and assembly. Check where the compiler vectorises scalar code. Keep structural discovery (e.g. the bitmap index) separate from scalar versus vector realisation of the same strategy.
- **Memory-heavy.** Use the initial and refined hash family and direct lookup from Experiment 26. Distinguish allocation and layout improvements from backend changes. Charge index construction, batch reuse and destruction as before.
- **Control-flow-heavy.** Use billing/filter aggregation or a second existing worker with material differences in branch structure, loop form or specialisation.

Select early, intermediate and final successful revisions from independent agent histories by a rule set before new ablation timings are inspected. Include structurally different families, at least one slow or unsuccessful seed as well as winners, and same-family refinement trajectories. Do not mistake a change of algorithm for increasing explicitness within one algorithm. Classify the explicit decisions in the source (allocation policy, static specialisation, loop organisation, intrinsic, explicit memory or machine form) without using new performance measurements to label the implementations. Record ancestry and linked-code equivalence.

A practical first corpus is 12–24 representative sources/IR definitions, with a broader archived subset for validation if cheap. Reserve whole trajectories or implementation families and fresh workload regimes before choosing reduced pipelines or pass groupings based on results. Keep the original recorded winners and their compiled versions as references. Assess the same source across configurations as the main paired comparison. Use absolute and within-trajectory performance for comparisons of different sources. A pilot may simplify the corpus if the toolchain cannot faithfully reproduce a meaningful boundary.

Freeze the primary pairs and the decision each pair varies. Include at least one family with independent development and reserve trajectories, plus a whole unseen family for the corpus-wide test. Keep descendants of a common seed together. Where historical revisions change several decisions at once, add a small matched edit if practical or label the result as a combined change. Treat compiler vectorisation of an unchanged scalar source as an observed outcome of a cell.

## 28.3 — Preliminary milestone — establish replayable compiler boundaries

Use the **same compatible LLVM build** for IR generation, inspection, transformation and native lowering where possible. Rust may use a patched LLVM build. Check compatibility beyond the major version. Record exact rustc, clang/LLVM tool versions, target triple, CPU/features, data layout, code model, relocation/PIC model, ABI, overflow/debug checks, panic behaviour, linked standard libraries, codegen units, and linker settings. Avoid LTO initially so the caller and worker boundary is controlled. If some toolchain metadata is lost in standalone replay, identify the resulting difference and limit attribution to the pipeline actually tested.

Use five checkpoints.

| Artefact | Meaning |
| --- | --- |
| A | Rust frontend/MIR lowering into LLVM IR, before the usual LLVM optimisation pipeline, or the original hand-written LLVM IR |
| B | LLVM IR after chosen middle-end transformations |
| C | Target-specific LLVM Machine IR after instruction selection and before register allocation, or another explicitly identified legal checkpoint |
| D | Machine IR after allocation and selected late machine passes |
| E | Assembly, relocations, linked object and reachable worker code |

Rust documents `-O -C no-prepopulate-passes --emit=llvm-ir` for obtaining LLVM IR without the usual LLVM passes. Keep the frontend/MIR configuration fixed at a normal release setting when obtaining A. Earlier Rust optimisations remain in effect. Capture normal emitted IR and object/assembly for reference. Use a compatible `opt` to inspect and apply explicit pass pipelines, and `llc` for independent native lowering. Check any residual LLVM transformations that rustc runs outside the usual pipeline. Record the actual pass trace, not just the intended flags. Use the [rustc codegen options](https://doc.rust-lang.org/rustc/codegen-options/index.html), [opt](https://llvm.org/docs/CommandGuide/opt.html), [pass manager](https://llvm.org/docs/NewPassManager.html), [debugging LLVM](https://llvm.org/docs/DebuggingLLVM.html) and [LLVM Machine IR reference](https://llvm.org/docs/MIRLangRef.html). Discover which options and pass names the pinned build actually supports.

### Feasibility checks from the proposal review

On this host the Rust 1.99.1 toolchain provides matching LLVM 23.1.1 tools in `$(rustc --print target-libdir)/../bin`. The system `opt` and `llc` are LLVM 19. Resolve and record the Rust-distributed paths and versions explicitly. A temporary compilation check replayed emitted bitcode, applied standalone `default<O3>` to the early bitcode and tried stopping and restarting immediately before the greedy allocator.

| Worker | Optimised bitcode through standalone lowering versus rustc | Machine IR restart versus uninterrupted standalone lowering |
| --- | --- | --- |
| Bitmap and compaction starters | Matching text bytes | Matching objects |
| Billing banks | Matching text bytes | Matching object |
| Standard hash lookup | Three worker bytes differed after matching function and data sections | Parser rejected the emitted `!range` metadata |

These checks covered object files only. Repeat them with the actual caller, link, oracle and resource checks before admitting a worker. Record section flags and inspect relocations even where raw text agrees.

### Admission to the main comparison

- Compile the ordinary reference and replay its emitted B through the standalone backend with matching target settings.
- Apply the ordinary LLVM optimisation policy to A and compare the resulting B and native code with the normal compilation. The Rust pipeline need not exactly equal standalone LLVM `default<O3>`. Establish the nearest faithful reference and report any remaining differences.
- Reproduce native outputs and caller assumptions at each replayable stage. Use exact object hashes when possible and normalised reachable graphs when names/layout differ. Verify IR and machine functions where supported. Retain important differences even when both binaries pass the oracle.
- Confirm that changing the middle-end leaves the backend settings constant and changing the backend leaves the chosen B unchanged. Even `llc -O0` includes lowering and can change allocation and selection together. Identify mandatory legalisation, instruction selection, allocation and ABI operations versus optional optimisations.
- LLVM verifier success and native tests leave functional equivalence open. Record assumptions about metadata, poison, undefined behaviour and the target. Keep user-specified intrinsic preconditions identical between configurations. Do not introduce new alignment, aliasing or overflow promises to gain speed.

Start with one small worker. Before scaling up, demonstrate a reproducible A → B → linked executable route, and pass the independent checks. Before deleting passes from a printed pipeline, replay its unedited expansion and verify it reproduces the full reference. If expansion fails, restrict ablations to supported controls with a reproducible baseline. Then classify each worker.

| Replay result | Permitted comparison |
| --- | --- |
| Standalone replay reproduces the ordinary build's relevant code and caller assumptions | Compare pass effects against the matched conventional route |
| Standalone route is reproducible and valid but differs materially from rustc | Compare variants against that standalone full baseline and show ordinary rustc separately |
| No valid, reproducible LLVM IR route | Record the failed boundary and omit that worker from the affected contrasts |

If no worker qualifies, report the feasibility result before attempting ablations. Machine IR restart is a separate, optional test per checkpoint. A failed restart leaves valid LLVM IR comparisons intact.

## 28.4 — Middle-end pass group ablation

Use fixed A artefacts and a fixed backend policy. First measure canonical/minimal, conventional, and some targeted combinations. Then decompose the actual normal pipeline.

Map these initial families to the passes available in the pinned LLVM build.

| Family | Examples or purpose |
| --- | --- |
| Canonicalisation | SSA promotion, instruction combining, control-flow simplification, required normal forms |
| Interprocedural | Inlining, specialisation, attribute inference, dead argument elimination |
| Scalar redundancy | GVN, common expressions, dead code/stores, constant propagation |
| Loop structure | Rotation, invariant motion, induction variables, unrolling, unswitching, distribution/fusion where applicable |
| Vector | Loop and SLP vectorisation, distinguishing explicit vector input from introduced vectors |
| Memory | Scalar replacement, forwarding, load/store combining, allocation-related opportunities |

Groups are operational categories, not disjoint semantic claims. Some passes belong to more than one category or run repeatedly at several scopes. Record group membership, original order, nested pass managers, pass options, occurrences and dependencies. Choose a baseline canonicalisation policy before performance results. Charge it wherever subsequent passes require it. Preserve required analyses and legal transformations. LLVM `opt -passes=...`, `--print-passes`, pipeline tracing/printing, IR verification and before/after/changed-IR diagnostics are useful here. `-opt-bisect-limit` can help locate a decision, but disables only participating optional transformations beyond a limit.

### Ablation and pipeline minimisation

1. **Additive.** Start at the canonical baseline. Add one family at a time, then a small set of plausible combinations.
2. **Subtractive.** Start from the recorded full pipeline. Remove one family of optional passes at a time, keeping the order of everything else. If a flag changes more, identify the complete intervention.
3. **Interactions.** When the two directions disagree, test selected pairs such as unrolling and vectorisation, canonicalisation and memory elimination, or inlining and scalar simplification. Measure the four combinations with everything else fixed where feasible. Use staged replay to distinguish enabling effects from independent gains.
4. **Minimisation.** Start each search from the same qualifying pipeline. Try removing optional groups, then individual occurrences, preserving relative order, scope and prerequisites. Run at least two predeclared deletion orders, for example forward and reverse. After an accepted deletion, continue from the smaller pipeline. Revisit earlier failures if budget permits. An invalid deletion establishes a dependency or tooling limitation to investigate. Only a valid comparison can establish a performance cost.

Accept a deletion only if all required development cases still pass the contract and the class-level performance criterion in 28.7 **against the fixed full reference**. Comparing only with the preceding step could accumulate substantial losses. Confirm finalists on independent development samples before freezing. Keep distinct qualifying sequences, their common occurrences and their differences. A pass retained by every attempted order is a candidate for further investigation. A bounded search cannot establish a globally minimal pipeline.

Before scoring, cap the initial sweep (roughly 8–15 pipelines per core worker), further deletion trials per order, interaction studies and total machine time. Give the orders equal limits. Record attempts, stopping reasons, verification failures and evaluation costs even when outputs repeat. Reuse timings for identical linked binaries under identical conditions. For identical IR, require the same downstream inputs and settings before reusing results. Normalised worker identity alone can hide placement differences.

### Follow consequential decisions through lowering

Choose a small number of material gains, regressions or surprising null results on development data. For each, define an observable property such as a shared index build, a surviving bounds check, a vector reduction or a spill. Trace the same property across these stages.

| Stage | Evidence to retain |
| --- | --- |
| Source | Intended decision, semantic justification and preconditions |
| A | Which parts the frontend already expressed, obscured or removed |
| Middle-end | First relevant change, enabling and consuming pass occurrences, before/after IR and remarks |
| B | Whether the decision survived, was undone, or reappeared in another form |
| C and D where available | Selected instructions, register constraints, spills and later changes |
| E | Actual linked caller and worker, placement and paired performance effect |

For a meaningful intermediate state, lower it with the fixed backend when legal. Also compare with and without the suspected occurrence while retaining the same downstream pipeline where possible. This distinguishes the point where a decision becomes visible from evidence that it affects the final executable. Record attempted explicit decisions that the compiler reverses, including beneficial reversals. Mark unobservable stages and confounded interventions.

### Questions for the ablations

- Does scalar source lose the main gain when vectorisation is removed, while equivalent intrinsic/explicit-vector source retains it?
- Does explicit inlining/specialisation still benefit from other transformations, for example simplifying the now-visible constant bounds?
- Does the middle-end remove expensive high-level abstractions even in agent-optimised code?
- Which transformations remain useful after a human/agent has already made important structural decisions?
- Does a small pipeline deliver within a practical margin (e.g. 5%) of full optimisation on **each** workload class? Can it outperform the full pipeline without overfitting?

## 28.5 — Backend decomposition and Machine IR

Choose a few fixed B inputs. Include scalar and explicit-vector implementations of the same operation and a more substantial memory or control-flow worker. Cross minimal/selected/full middle-end outputs with feasible backend alternatives. Hold target/ABI fixed. Compare normal and lower-effort backend settings and, where the installed tools expose them safely, targeted controls affecting instruction selection, register allocation, scheduling, copy/peephole optimisation and late layout. Document which mechanisms change together. Avoid claims about isolated benefits from a flag that silently changes an entire pipeline.

Run a bounded pilot with LLVM's serialised Machine IR.

- Dump at useful supported boundaries with `llc -stop-before` or `-stop-after`. Inspect virtual-register operations, live ranges, register classes, selection, frame/spill information and scheduling constraints.
- Attempt clean resumption from a compatible checkpoint and compare against uninterrupted object generation. Use `-run-pass` where available for a single machine pass, and verify machine instructions. Record unrepresentable state, version-specific options and failures rather than assuming arbitrary restart is possible.
- Compare pre-/post-allocation instruction counts, spill/reload traffic, stack size, live ranges, moves, instruction forms and schedule. Measure linked executables where replayable. Try recognised backend allocation/scheduling variants on the same input. Check for changes in lowering before attributing effects to the allocator.
- For a small worker, supply selected machine instructions with virtual registers and let LLVM allocate and lower them, if supported. In a separate variant use explicit physical registers at a suitable stage and continue the necessary late lowering. Compare with the corresponding complete assembly implementation. Record the executable identity and every assumed register, memory and calling invariant. Treat all manually edited machine code as a new candidate requiring independent checks.

Machine IR is a compiler-internal, target-specific representation. It can reveal useful degrees of control even if it is unattractive as a persistent source format. Cap time spent on serialisation during the pilot. If a checkpoint cannot be replayed reliably, report why and continue with matched LLVM IR-to-object and assembly comparisons.

## 28.6 — Explicitly recover or retain consequential decisions

Select a few consequential development cases from 28.4 and 28.5, covering vector, memory and control-flow decisions where feasible. Give fresh agents the same starting implementation, contract, target, public inputs, build and timing interface, and objective. Ask for a correct delivery that preserves or improves conventional performance using fewer implicit optimisation steps. Freeze the common default delivery pipeline and the actions available to each arm.

| Agent arm | Evidence available | Permitted changes |
| --- | --- | --- |
| A · Source | Ordinary compiler diagnostics, final IR and disassembly | Source only |
| B · Inspection | A plus relevant pass traces, intermediate IR, diffs and remarks | Source only |
| C · Control | The same evidence as B | Source, pass selection and ordering, editable LLVM IR, and machine forms only at supported boundaries |

**B versus A** measures the value of exposing pass-level evidence for source work. **C versus B** measures the additional value of control and editing together. Log what C actually uses. Replay its source alone through the common pipeline when possible to distinguish a source improvement from dependence on a selected pipeline. Keep the same initial evidence for B and C. Exclude retained winning implementations and reserve results from all packets.

Use small equal active budgets including inspection, editing, builds, checks and timing. Repeat the same cases in independent blocks. Record the cost of preparing the extra evidence separately. Freeze the public selection rule before launch. Nominate one delivery per session at the deadline, with the unchanged starter available under the common default pipeline. Use the original full build as the common performance reference for all three arms. A hidden failure remains a failed delivery. Compare absolute times, class-level qualification, decision preservation, active effort and failed attempts. Avoid inferring a general agent advantage from a handful of cases.

### Reconstruction controls

- Compile the untouched source and each changed source with the common minimal or selected pipeline and with the full pipeline. Retain resulting gains, complementarity and interference.
- Replay the exact compiler-emitted IR as a storage control. Compare it with an independently edited IR or explicit recipe under the same backend. Credit successful replay separately from reconstructing or understanding the decision.
- Where feasible, compare edited Machine IR with the necessary late lowering and with complete assembly. Record exact code correspondence, normalisation and assumptions.
- For each retained artefact, identify what a semantic change would invalidate and which checks require repetition. Retain readable versions and reproduction instructions. Use scoped proofs where useful and keep sampled native evidence distinct from proof.

## 28.7 — Robustness and accounting

### Transfer of reduced pipelines

Use the same qualification rule at three scopes. Select one primary pipeline per scope and training unit using development evidence only. Prefer fewer optional pass occurrences among qualifying candidates, breaking ties by worst class ratio and then a fixed pipeline identifier. Retain alternative qualifying sequences for analysis. If nothing smaller qualifies, record that result and keep full as fallback.

| Scope | Selection data | Frozen test |
| --- | --- | --- |
| Implementation | One development implementation | New workloads and held-out equivalent edits of that implementation |
| Family | Several development implementations of one strategy | An independent, unseen trajectory in the same family |
| Corpus | All development families | An entirely unseen family, as well as the reserved within-family trajectories |

Where feasible, apply a single implementation's pipeline to its held-out relatives too, using a donor fixed before reserve. For a wholly unseen family, only the corpus-wide policy has a directly applicable trained choice. Do not tune a per-implementation winner on the test source and call it transfer. Report any later retuning separately.

Freeze pipeline definitions, assignment rules and nominations before opening reserve. Test new inputs on familiar code and new code on familiar regimes separately, then combine the shifts. Report coverage, worst class loss, fallbacks and effort at each scope. Charge every search, including unsuccessful orders, separately from recurring compilation and execution. Show how many times each policy was actually reused.

### Robustness and qualification

Generate semantically equivalent perturbations such as extracting a helper, changing an equivalent index expression, reordering independent computations or adding a wrapper. Keep caller contract, target, resource obligations and explicit intent fixed. Reserve a perturbation that played no part in selection. Check the oracle, repeat the decision trace and compare the full, reduced and explicit routes for decision preservation, layout and timing variability. Classify changes to preconditions or resource requirements separately.

Use paired, shuffled, warmed timing with independent seeds, the same caller, linker settings and ABI within each comparison. Keep class regressions, code size, memory, dispatch and preprocessing visible. Measure fresh processes separately where relevant. Set the repetition count, summary of paired ratios, uncertainty rule and practical margin in the pilot. Start with 5% and adjust both thresholds below together if pilot noise warrants a different margin. For a reduced pipeline to qualify, require correctness, resource compliance and time at most 1.05 times full **on every required class** under the frozen rule. Keep faster results eligible. Use a two-sided multiplicative band from 1/1.05 to 1.05 around unity for the interaction in 28.1. Require evidence within that band to claim independence. Repeat marginal or surprising effects across verified placements and check sibling activity. Report unstable classifications as unresolved. Keep link-time or post-link optimisation as a bounded follow-up if warranted.

Record all setup, toolchain/build, pass execution, linking and benchmark costs, analysis and agent effort. Distinguish pass counts, unique intermediate IRs and actually distinct linked workers. Compilation latency is a useful secondary outcome, not the central success metric. Compare ordinary builds too: a reduced pipeline run through extra standalone processes may be much slower even if it does less transformation work. Do not assert a practical build-time saving without measuring the actual workflow.

## 28.8 — Deliverables and interpretation

Retain the following under `experiments/28-compiler-decomposition/`.

- Frozen protocol, matched pairs, ancestry, workload splits, budgets and qualification rules.
- Toolchain identities, replay admission by worker, expanded pipelines, traces, stage commands, artefacts or reproducible manifests and hashes, including failed restarts.
- Absolute times and paired interactions for source explicitness, middle-end and backend effort, with raw class timings, correctness, resource and placement controls.
- Additive and subtractive results, deletion histories, alternative qualifying pipelines, decision traces through linked code and evidence of compiler reversals.
- Transfer and robustness results by scope, search and recurring costs, agent nominations and the two matched contrasts for inspection and control.

Classify each major effect as required generation, profitable optional refinement, enabling normalisation, redundant with explicit decisions, harmful in context, or unresolved. State which observations support the classification and where they cease to hold.

Conclude which mechanisms should remain in a default pipeline, which agents could invoke selectively, and which outcomes merit retention as source, recipes or lower-level artefacts. Address how much the recommendation depends on the implementation, target, caller and workload. A pass with little effect in one corpus may be essential elsewhere.

Revisit the [deferred cross-representation proposal](experiment-28-cross-representation.md) after this experiment, with evidence about which representations and transformations are worth investing in and where reusable correctness arguments would have the most leverage.
