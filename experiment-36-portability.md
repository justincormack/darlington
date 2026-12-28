# Experiment 36 — The economics of portability

**How much extra work does a second architecture cost, and how much of that cost can shared semantics and verification save when implementations differ?**

[Experiment 35](experiments/35-verified-low-level-evolution/report.md) found that assembly was competitive to maintain through one bounded arithmetic-library history on AMD64. Complete-client performance was similar to Rust. Changing how the verifier expressed carry recovered six of seven unresolved alternatives on unchanged machine code. A complete retained refinement accelerated recovery of the starting theorem but showed no recurring saving over local helper contracts across two edits.

Portability could change that balance. A compiler may adapt a shared implementation cheaply, yet a single source edit can invalidate two machine proofs. Conversely, independent native implementations may reuse enough mathematical reasoning and optimisation knowledge to make the additional work affordable. [Doppio](https://leanprover.github.io/doppio/) motivates the separation between a Lean model and native code. Use the arithmetic library to test it at a tractable scale.

Distinguish four kinds of portability.

| Kind | Observation |
|---|---|
| Semantic | The same mathematical, memory, error and resource contract applies on both targets. |
| Implementation | An unchanged worker lowers on both machines. Record any target wrappers, overrides or duplicated algorithms. |
| Performance | Useful decisions survive lowering or can be recovered with measured local effort. |
| Evidence | Proofs, invariants, mappings and performance discoveries survive under explicit assumptions. |

The competing hypotheses are that a conventional compiler buys cheap routine adaptation, that machine-oriented IR retains the useful decisions with little additional optimisation, or that separate native code can compete by sharing correctness arguments and discoveries. A hybrid with local overrides may be cheapest. Compare both the assigned representation and what maintainers actually retained.

## 36.1 — Feasibility and registration

Use little-endian Linux on AMD64 (x86-64, SysV) and Arm64 (AArch64, AAPCS64). Pin hosts, CPU models, ABI, target triples, features, compiler and linker settings, instruction tools, solver and Lean versions. Start with conservative features on each target. Record tuning and feature dispatch as separate refinements.

Before starting, register pilot and total ceilings, including setup, review, replication and unsuccessful attempts. Suggested starting allocation is up to three aggregate agent-hours for feasibility and eight more for the scored study. Adjust for actual access before committing to the budgets. Before scoring, freeze the API, inherited evidence, verifier versions, task order, per-task caps, acceptance criteria, workload classes and weights, training and independent reserve seeds, performance margins, replication rule and priority if time runs short. Calibrate timing margins with repeated identical-executable controls on each host. Use separate pilot and scored sessions. Match model, reasoning settings, aggregate budgets and access to profiling, compiler output and proof tools across arms. Use fresh maintainers for matched comparisons and keep the evaluator independent. Keep future tasks, other arms' solutions and holdout results out of worker packets.

**Native hardware gate.** Verify native access independently for each host. Cross-assembly, disassembly, symbolic execution and emulation can support porting and correctness. Record emulated tests separately from native tests. If one machine is unavailable, proceed with feasible proofs and porting work, report native measurements on the available machine and leave two-target performance, tuning and economic conclusions requiring both measurements pending. Never time QEMU as a proxy for native performance.

**Verification matrix.** Run this independently of the hardware gate. Start with Rust and assembly. Use the same representative contract in both cells of each row.

| Computation | AMD64 | Arm64 |
|---|---|---|
| Fixed two-word modular operations | Reproduce the established check | Measure adding an ISA and ABI at fixed scope |
| Variable-trip exact addition | Measure adding induction and a tail on the established ISA | Measure what transfers when both challenges apply |

Keep separate clocks for machine support, implementing the computation, writing reusable arguments and applying them to each linked build. The bottom-right cell inherits earlier work. Record those dependencies and avoid treating the four cells as independent samples.

Retain the [Experiment 35 assurance matrix](experiments/35-verified-low-level-evolution/pilot/assurance.md). Record native tests, checked mathematical model, checked implementation semantics and exact linked-byte correspondence separately for each routine and composed entry on each target. State what was proved, checked under assumptions, tested, trusted or left open. Audit the theorem, assumptions, solver queries, loaded code, direct targets and dependencies independently. Identify trusted decoders, parsers, ISA and ABI models, loader and manual bridges. A solver-backed check and a Lean kernel proof have different trust boundaries.

## 36.2 — Fixed-width porting control

Reuse the [final Experiment 35 implementations](experiments/35-verified-low-level-evolution/library/evolution.md), including multiply-add, the polynomial client and the exact-alias caller. Preserve the [modular arithmetic API](experiments/35-verified-low-level-evolution/library/api.md) and [caller contract](experiments/35-verified-low-level-evolution/library/alias.md). Factor the public data and error contracts out of the AMD64 register conventions. Supply an equivalent ABI-facing harness for each target. Account for adapters, structure returns, stack use and any generated helpers.

First reproduce the AMD64 Rust and assembly checks. Carry one complete addition entry with carry, capacity errors and conditional stores through the Arm64 machine check. Then attempt the rest of the fixed library, including the real call from the adapter to the polynomial worker. Report exactly which entries and callees were covered. Count inherited work separately from the new port. Use existing instruction semantics and decoders where feasible. Establish their coverage on the actual instructions before investing in extensions.

On both targets inject a lost carry, wrong branch or call target, out-of-bounds store and clobbered preserved register. Predict which check should fail. Refresh identities, verify that the semantic checks catch the mutations and include a harmless rebuild. Keep unsupported instructions and false acceptances visible. Do not build a processor semantics from scratch.

**Decision.** Publish the cost and assurance of the bounded port. Use it as a calibration control. Its inherited implementations and small state space make it unsuitable for estimating the cost of a fresh library.

## 36.3 — Principal case and loop correspondence

### Accumulate a sequence of unsigned integers

Build a small library with comparison, normalisation and exact variable-length addition. The principal client sums a sequence of unsigned integers into a caller-owned destination. It must process a runtime number of operands and limbs. Exercise unequal lengths, a common prefix, an unmatched tail, carry propagation through the tail and a possible final word. Keep the two-word control's modular arithmetic separate.

Freeze a single specification and independent natural-number oracle for all arms before pilot implementation. Use these rules for the starting contract.

- Values are arrays of little-endian 64-bit limbs with explicit logical lengths and capacities. Permit leading zero limbs. The empty sequence sums to zero. Success returns the minimal length, zero for zero, writes exactly the live prefix and preserves the output suffix.
- The exact final result determines output capacity failure. An internal temporary cannot impose a stricter limit. Specify malformed metadata, insufficient scratch and insufficient output statuses and their priority. Distinguish rejected requests from calls outside the memory preconditions. Every admissible call must return.
- Require a single published scratch allowance as a function of public input sizes. Define which metadata and buffers are readable at each validation step. Rejected metadata and scratch requests leave all caller buffers untouched. After validation, private use of the supplied scratch is permitted even on output overflow. No error permits any store to the destination or inputs. Count scratch provisioning, prepasses, copies and final commit in the complete request.
- Start with disjoint client buffers. For the addition routine cover disjoint output and exact alias with the first operand, using entry values and sufficient backing storage. Exclude partial overlaps. Reserve a later change to the client's alias permissions. Specify descriptor separation, empty-buffer access, alignment, maximum representable lengths, byte-count and pointer arithmetic, nonwrapping mapped regions and stack bounds on both machines.

Test empty and singleton sequences, all-zero and noncanonical inputs, short and long operands, mixed lengths, sparse and dense words, carry chains, near-capacity successes, late overflow, invalid suffixes and prefilled output. Include guarded boundaries, ABI probes and sentinel checks. Separate successes and errors in timing. Use common logical requests and compare full status, length and memory effects against the oracle on both targets.

Potential decisions include reusing scratch, delaying normalisation, exploiting known lengths, specialising equal-length operands, avoiding work on zero limbs and changing carry scheduling. Protect the freedom to discover other strategies. Keep examples and future workload shifts out of implementation packets.

### Verification gate

Separate five layers of evidence.

1. Public semantics and interface contract.
2. Reusable arithmetic, encoding, bounds, prefix, suffix and alias facts.
3. Algorithmic and representation invariants.
4. Mapping of abstract states to registers, flags, pointers, scratch and memory at loop boundaries.
5. Instruction semantics, ABI, control flow, linked bytes and environment.

Use induction or a checked loop summary over the full declared length domain. Establish entry, preservation, progress and termination, tail transitions, final carry and exit. Connect the consumed prefix, outstanding carry, unread input and permitted writes to actual instructions and addresses. Check the zero-trip case, alias safety and the caller's use of the result. For the accumulator also establish the outer invariant over operands and the final capacity and commit policy. State any remaining gap between a verified worker and its client. Fixed unrolling and sampled lengths cannot discharge a variable-trip obligation.

**Require checked variable-trip addition on both architectures for the main verified portability comparison.** Establish feasibility on pilot loops, then apply the gate again to the exact linked instructions of each scored version. Match the obligations on both targets. A verified Rust versus assembly result requires both arms to pass on both targets. Require checked composition for whole-client claims. If the gate fails, publish the matrix and continue the tested comparison where feasible. Report stronger partial results separately. Do not change the contract to make the two machines appear equivalent.

### Matched study of state mappings

Freeze one loop, the abstract invariant, machine semantics, tools and exact theorem. Give fresh maintainers either the invariant alone or the invariant plus a concrete register, flag and address mapping. Both must check the correspondence. Exclude withheld mappings from generated files and tactics. Charge the mapping's construction and review. Measure starting recovery separately from repair after a frozen instruction-changing edit such as unrolling or pointer reassignment.

Run first on AMD64. Where feasible repeat on Arm64 and distinguish transfer of the abstract invariant from transfer of a source-machine mapping. Keep these trials separate from the porting ledger. Outside this comparison, allow different invariants and algorithms. At each milestone record which layers were reused unchanged, instantiated, adapted, reconstructed or manually reviewed.

## 36.4 — Four-way lowering and initial port

| Arm | Retained implementation and generation | Question |
|---|---|---|
| A | Rust with explicit source choices, conventional rustc/LLVM | How much adaptation does the ordinary compiler provide? |
| B | Explicit portable LLVM IR, minimal realisation passes and optimising backend, full optimisation as control | Do explicit decisions survive a reduced pipeline on both machines? |
| C | Cranelift IR (CLIF), pinned optimisation settings and native backend | Does a more direct lowering route preserve those decisions economically? |
| D | Separate AMD64 and Arm64 assembly, assembler and linker | How much work can shared proofs and discoveries save when native implementations differ? |

All four arms share the mathematical contract, appropriate Lean evidence and the same acceptance service per target. Attempt the lowering diagnostic, the initial port of the principal computation and the first matched maintenance change in each arm. Record failures at their caps. Prioritise full histories for A and D. Before scoring, register the rule for extending B or C, requiring comparable assurance, competitive performance on both targets and enough remaining budget to finish the same changes. If native measurements are missing, leave performance-based promotion undecided. Omit additional language controls in this study.

**Lowering diagnostic.** Inspect carry-in/out addition, wide or high-half multiplication, length operations and a short memory loop on both machines. Use the actual [LLVM IR](https://llvm.org/docs/LangRef.html), [CLIF](https://github.com/bytecodealliance/wasmtime/blob/main/cranelift/docs/ir.md) and [builder](https://docs.rs/cranelift-codegen/latest/cranelift_codegen/ir/trait.InstBuilder.html) versions under test. Compare isolated and in-context output. Record wrapper work, local simplification, flag or carry materialisation, spills, addressing, broader optimisation and residual gaps as in [Experiment 33](experiments/33-predictable-lowering/report.md). Do not require identical instruction counts across ISAs. Separate the cost of authoring IR and lowering tools from recurring backend work.

**First implementation.** Start scored work on AMD64 with independent maintainers, a common API, the same training opportunities and a frozen conventional release baseline per machine. Keep diagnostic solutions and verifier pilot implementations out of scored packets. Record what each author inherited. Freeze the first accepted version and any first refinement before the Arm64 task. Authors may know the two targets, but only AMD64 performance is scored at this checkpoint.

**First port.** Release each arm's own AMD64 code, proof artefacts, explanations and relevant measurements. For A–C lower the unchanged worker first, isolating data layout, ABI and object wrappers. Retain failures and time to the first working version. For D allow translation or rewriting from the same semantic contract. Freeze the first accepted port before an equal, separate refinement budget. Compare first and tuned versions against each target's own baseline. Account for rechecking even when the source did not change.

Permit narrow target-specific overrides in all arms and shared macros or templates in D. Charge intrinsics, duplicated code, dispatch, generation and feature detection. Report what is actually shared, selected or regenerated and which decisions survive. Preserve the unchanged portable control. Avoid building a general-purpose language or allocator.

## 36.5 — Measure the incremental cost of two targets

After both ports exist, fork selected mandatory changes **within each arm**. Start both sessions from the same accepted checkpoint, including the same inherited AMD64 implementation and common proofs. The single-target maintainer has no Arm64 delivery obligation. Supply the second target's existing artefacts to the dual-target maintainer. Record any inherited specialisations already present in shared source. This estimates the cost of continuing support once the ports exist.

| Independent session | Required delivery |
|---|---|
| Single target | Implement, test, verify and review the change on AMD64 |
| Dual target | Deliver the same change and assurance on AMD64 and Arm64, including coordination and regression checks |

Match the edit, AMD64 inputs, assurance requirements, reviewer rules, available tools, agent model and reasoning settings. Use equal aggregate effort ceilings per session. Track elapsed time separately if work overlaps. Freeze both submissions before sharing results. Continue only the dual-target history. The single-target control is research overhead outside that history.

For each completed pair compute the **portability premium** as dual-target cost minus single-target cost. When single-target cost is above zero, also divide the signed difference by that cost. Break down implementation, proof construction and repair, tests, replay, tuning, review and coordination. Report both inclusive cost and marginal cost with tools available. If either session misses the cap, show functionality and assurance at the deadline and any defensible bound. Never substitute the cap for an observed completion time.

At minimum fork the first functional change for every viable arm and the post-divergence caller change for A and D. Repeat the latter pair independently from the same checkpoints. Counterbalance assignment order. If practical, repeat a port in the reverse direction to assess dependence on the starting architecture. Distinguish repeated timings from independently authored ports.

## 36.6 — Divergence and subsequent maintenance

Release one packet at a time. Freeze the exact edits and hidden tests after calibration. Functional, representation and caller changes require delivery. Optimisation rounds permit retaining the previous version with a measured reason.

| Round | Status | Packet and observation |
|---|---|---|
| 1 | Mandatory, matched | Add a public operation, for example summing a batch into a nonzero initial value. Keep the existing caller. Measure first recurring portability cost. |
| 2 | Exploratory | Change the length and sparsity distribution. Seek a useful algorithmic change on one target, assess its applicability and measure transfer on both. |
| 3 | Mandatory | Change the persistent representation or the contract between routines. For example, carry an active length and a separate upper bound across additions, with final normalisation at commit. Require a real producer and consumer. |
| 4 | Exploratory | Give each target its own tuning opportunity on the same public workload. Permit different schedules, unroll factors, fast paths or algorithms. Freeze both outcomes and the preceding pair of versions. |
| 5 | Mandatory, matched | Require the accumulator destination to be allowed to coincide with the first operand, preserving the original inputs on late failure. Preserve disjoint behaviour. Apply the identical requirement on both targets. |

The representation change must affect a live boundary or persistent state, with an observable change in the obligations or generated implementation. If the calibration example already holds, select a different change by a rule fixed before release. Avoid a private conversion immediately followed by its inverse.

**Deliberate divergence.** Encourage independent local choices in round 4. Preserve any shared implementation with conditional paths as well as separate native versions. If tuning yields no material divergence, run a separately costed maintenance trial on two correct, genuinely different variants satisfying the round 3 contract. Label this a controlled stress test and keep slower variants out of the performance history. If no such pair exists, mark divergence untested.

Apply round 5 after the split. Where feasible give fresh maintainers the same change from the pre-split checkpoint as a control for the cost of divergence. Check for omissions on either target, differences in error priority and write effects, invalidated assumptions, duplicated repairs and target-specific regressions. Compare the proportion of proof layers still shared and the cost of preserving overrides or reuniting implementations. A single source file with two specialisations can incur the same coordination work as two files.

Retest earlier workloads and both shared and specialised paths after every change. Include a shift where a legal shortcut can lose its benefit and a caller change that invalidates an earlier precondition. Independently check exported behaviour and cross-target agreement against the oracle. Record incomplete mandatory deliveries, abandoned optimisations and unresolved proofs separately. A previous version remains eligible only for tasks it still satisfies.

## 36.7 — What transfers without the implementation?

Choose one semantic opportunity and one machine-local opportunity by a preregistered rule from pilot or separate exploration. Examples include avoiding repeated normalisation and a particular flag schedule. Include negative or uncertain transfers. An evaluator checks legality, applicable preconditions and destination benefit independently, keeping those results hidden from maintainers. Use separate training and confirmation inputs. Avoid selecting only destination winners.

On a frozen destination implementation give fresh sessions the same API, baseline, destination profile, checker, task and budget. Vary only the material from the originating machine.

| Packet | Additional material | Contrast |
|---|---|---|
| 0 | None | Independent discovery |
| 1 | Optimised code or diff with ordinary build context | Direct implementation reuse |
| 2 | Explanation, applicability conditions, semantic properties and workload observations, without implementation or proof | Reconstruction from knowledge alone |
| 3 | Exactly the code from 1 and the explanation from 2 | Value of combining code and explanation |
| 4 | Packet 3 plus a reusable checked property or transformation proof | Incremental value of checked evidence |

Keep packet 2 free of hidden implementation details in generated code, proof dependencies and scripts. Omit packet 4 where no appropriate proof exists. A theorem about the originating instructions cannot discharge destination correspondence. Charge the original discovery separately from the incremental cost of preparing, checking, transferring and maintaining each packet. Use the B/C ports as descriptive comparisons unless inputs are genuinely matched.

Classify the observed transfer as the same strategy working directly, the insight working after a change of strategy, or the opportunity being inapplicable or unprofitable. Score the maintainer's decision independently of its implementation. Credit a justified rejection when the evaluator confirms a violated precondition or no material destination gain under the registered rule. A timeout, unproved attempt or unexplained refusal is not evidence of correct rejection. Leave ambiguous outcomes unresolved. Record verified success, recovered preconditions, invalid candidates, effort, destination performance and any regression. Include a fresh related caller where feasible.

## 36.8 — Verifier evolution, economics and decisions

### Freeze the first comparison

Freeze the common verifier, rules, timeouts and allowed proof interfaces per target after the pilot. Permit routine-specific proofs and mappings under that interface, charging them to each delivery. Keep shared verifier changes in a separate version. Preserve failed obligations, counterexamples, timeouts and the original scores. If a false acceptance is found, invalidate affected claims and audit the dependency closure before reporting.

Classify each repair by the narrowest layer that changed.

| Repair | Test for reuse |
|---|---|
| Mathematical lemma | Replay on both architectures and across arms |
| Algorithmic invariant | Apply to other implementations of the algorithm |
| State correspondence rule | Try other register allocations, loop shapes and targets |
| Instruction or ABI semantics | Try independent implementations on the same ISA |
| Concrete register or control-flow mapping | Try a changed lowering or layout of the same implementation |

Then allow a separately budgeted intervention. Charge diagnosis, construction, review and replay. Recheck **all** prior successes, failures and mutations on unchanged binaries. Freeze the repaired verifier before revealing fresh, independently produced implementations or edits excluded from repair development. Report recovered cases, regressions, false acceptances and fresh coverage separately. [Experiment 32](experiments/32-vector-semantics/report.md) showed how different these results can be. Publish the revised comparison alongside the original. Never backdate a repair.

### Four primary measurements

1. Cost of the first accepted AMD64 delivery at each assurance level.
2. Incremental cost of adding Arm64, separating machine infrastructure, first port and subsequent refinement.
3. Recurring cost of maintaining both targets and the matched premium over a single target.
4. Best accepted per-target performance and resource use at common cumulative budgets, with missing functionality and proof obligations visible.

At each checkpoint use the same deployable pair of versions for both scores. Within each target, workload and placement divide complete-request time by the frozen conventional baseline's time on identical inputs. Lower is better. Report paired ratios, variability and all individual workloads. For each workload take the median paired ratio at each placement, the worst of those medians on each target, then the maximum across targets. A maximum of 1.12 means the worst measured case took 12% longer than its local baseline. Report the worst shortfall across required workloads alongside the per-target cost and performance frontiers. Leave the joint measure pending if a target is missing. Avoid comparing absolute times across machines or combining the best measurements of incompatible versions.

Freeze nominations on training data before independent confirmation. Use warmups, shuffled paired trials, fixed affinity and multiple controlled placements where feasible. Document cache, sibling, frequency and feature conditions. Require a material gain to survive the registered placement and regression rules. Measure complete requests including conversion, allocation and dispatch. Report isolated routine timings, code size, peak scratch and error-path costs separately. Report separate deployed sizes per architecture.

### Cost ledger and scope

For each observed trajectory compute

    cumulative cost = common preparation
                    + first-target setup and implementation
                    + second-target setup and port
                    + sum of shared edits, target-specific edits and revalidation

Count common work once. Show the cost from scratch where known and the marginal cost with inherited machinery. Separate verifier engineering from using the verifier. Break out proof and performance maintenance, repeated code generation, assembly, linking, review and coordination. Record agent effort, elapsed time, tool waits and CPU separately, avoiding double counting. Include replication, matched controls and evidence preparation in the campaign ledger. Keep them separate from what a single maintained product would cost. Use the observed horizon and uncertainty to discuss amortisation. A single paired history cannot establish a universal crossover.

Protect the verification matrix, paired A/D history, matched controls and independent review first. Preserve the four-way diagnostic, initial port and first change where feasible. Reduce optional extensions, additional tuning and transfer cases before cutting the core comparison. If a gate fails, report the remaining feasible questions and unfilled cells.

### Deliverables and questions

Under `experiments/36-portability/` retain the registration, host and tool manifests, specifications, harness, independent evaluations, assurance matrices, source, IR, proofs, mappings, port and evolution checkpoints, evidence packets, failed attempts, verifier versions and effort ledger. Bind every check and timing to exact source, object and executable identities and target settings. Retain raw observations and reproduction commands. Update the README with the results.

The report should answer the following questions.

1. At matched assurance and performance, what did the second target cost initially and on subsequent changes?
2. Which costs came from tooling maturity, which from sharing or duplicating code and which from coordinating divergent implementations?
3. Where did explicit LLVM IR or CLIF retain useful decisions with a reduced pipeline? What required local overrides?
4. Did a shared implementation, independent native code or a hybrid deliver the best observed two-target economics?
5. Which invariants, mappings, explanations and checked properties transferred, including when code was withheld or rejecting the idea was correct?
6. Which verifier improvements carried to fresh implementations? What specific recurring cost, if any, warrants a typed language or verified thin lowerer?
