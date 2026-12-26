# Experiment 32 — Reusable semantics for checking vector implementations

**Can reusable, checked machine-operation semantics make it substantially cheaper to establish the correctness of independently generated vector implementations?**

[Experiment 29](experiments/29-portable-verification/report.md) reused the same mathematical permutation theorem on 46 packed binaries, but the original checker could connect that theorem to none of their actual loops. [Experiment 30](experiments/30-machine-code-correspondence/report.md) improved local correspondence coverage to six of seven independently selected representatives, with subsecond checking after substantial construction and review. [Experiment 31](experiments/31-producer-evidence/report.md) found that routine producer annotations did not recover their recording cost. After addressing several scalar inference and modelling gaps, ordinary Rust vector output remained unsupported in two cases. Review took more time than either checking or manual reconstruction.

The hypothesis here is that encoding the *meaning of operations* once, and composing their checked effects with reusable mathematical arguments, may be more valuable than organising proofs around a fixed family of implementations. An agent should remain free to choose instructions, traversal, register allocation and representations. The checker should establish what the resulting executable does rather than recognise one favoured instruction template.

In Experiment 31 independent review consumed 381 of 581 seconds on the intended reconstruction cohort. **Can an untrusted agent supply a certificate that makes independent acceptance cheap?** Measure which parts of the previous review a checker can actually discharge. Treat the cost of building and auditing that checker as part of the result.

### Sequence and independent cases

Before either study begins, register separate development and reserve sets for this experiment and [Experiment 33](experiment-33-predictable-lowering.md). Identify source ancestry, authors, intended strategies, compiler variations, release order, fault controls and fresh inputs. Keep each family together. An independent evaluator holds back the source, disassembly, solutions and measurements for each reserve until its release. Shared historical workers are public controls. If a previously hidden family becomes visible through the other study, label it exposed.

Run 32 first. Freeze a versioned set of rules, supported operations, trust assumptions, controls and measured construction costs for 33. The lowering comparison in 33 can proceed even if this study produces no usable checker.

## 32.1 — Questions

1. Can a small instruction-semantics library cover materially different vector implementations, including compiler-generated output that was not used to design the library?
2. Is proving the effect of individual operations and compositional rules cheaper, in total and marginal effort, than establishing each loop's correctness separately?
3. Which gaps in coverage come from instruction meaning, data-flow/loop-state recovery, ABI/entry/exit reasoning, or the connection to the mathematical specification?
4. Can checked certificates reduce the amount of new argument and independent review needed for each new implementation or changed lowering without reducing assurance?
5. Does stronger admission exclude good measured implementations, and can a targeted rule extension recover them economically?

Do not require every program to be vectorised. Do not claim a general verified x86 interpreter or compiler. The primary outcome is the cost and coverage of establishing a specified correspondence claim about **fixed executable implementations**. This is not a search for the fastest new kernel.

## 32.2 — Corpus and scope of claims

Use the existing x86-64-v3/AVX2 host, pinned tools and callers from Experiments 27–31. Reproduce the relevant prior tests and receipts. Use the following release order.

1. **Primary — adjacent-word transitions.** Use the [Experiment 31 contract](experiments/31-producer-evidence/report.md). Develop on R1 and R3 at O3. Both are known AVX2 failures. Preserve adjacency across lanes, halves and blocks, as well as short calls and tails. Select the common idiom of obtaining per-word population counts from two nibble lookups and reducing the contributions. Include at least one different implementation of population count.
2. **Principal transfer — bitmap range scanning.** Apply the frozen rules to population counts of complete words with different progress and accumulation, then check partial words and query boundaries. Retain the [scan interface](experiments/28-compiler-decomposition/backend/vector.rs) and caller obligations. Keep prefix index construction outside this comparison.
3. **Extension — stable compaction and modular sum.** Use the ordered four-word permutation of Experiments 29–30. Check mask generation, actual table address and bytes, lane selection, widening, count, accumulation, write extent and tail. Score full-capacity output and the stricter prohibition on writes past the final count separately. Include workers valid under each contract and a full-width store that fails the stricter one. Reserve a separate budget so this extension cannot displace the primary comparison.

Commission 3–5 fresh primary sources and at least two independent scan sources, mixing ordinary Rust, explicit IR and assembly. Ask for the computation without prescribing a vector idiom. Freeze sources before lowering. Keep scalar, hybrid, unsupported and failed attempts in the inventory. Use the public corpus for cheap additional controls. If an intended contrast is missing, report the gap and commission any supplementary example in a separately labelled cohort.

### Transfer matrix

Select contrasts by inspection of the actual lowering, before scoring. Cross the following changes where feasible. Record which dimensions really varied. Multiple edits, compiler builds and placements of one source remain observations on one lineage.

| Contrast | Instruction semantics | Mathematical rule | State and control |
| --- | --- | --- | --- |
| Register reassignment | Same | Same | New bindings |
| Unroll or new induction variable | Same | Same | Different progression or handoff |
| Alternative population count | Changed sequence | Same result, new composition | Comparable traversal |
| Bitmap scan | Reused population count | Different surrounding specification | Query loop and partial words |
| Compaction | New operations | Ordered prefix and modular sum | Output cursor and writes |

Reserve a fresh family for the initial blind test and a **different** implementation for confirmation after each planned rule extension. Keep reserve faults separate from development controls. Freeze the initial instruction subset from public disassembly. Account for operations absent from that subset as misses.

### Evidence levels for each binary

| Level | Claim |
| --- | --- |
| Expression | A decoded vector instruction/short sequence computes a stated bitvector/lane expression under explicit premises. |
| Local group | One complete vector block or unrolled iteration extends the committed mathematical prefix correctly, with specified memory effects and continuation. |
| Function | Entry establishes the loop premises, every path maintains them, tails and return are correct, and specified resource/ABI/buffer conditions hold. |

The primary endpoint is local group correspondence at equal scope and assurance. Preselect a smaller full-function cohort covering compiler and hand-authored cases and both primary and transfer computations. Keep unresolved entry or cleanup explicit even if the local argument succeeds.

### Fixed group interface

Before authoring, publish a Lean relation for each task and the permitted premises at its header. Bind progress, legal block width, buffer capacities, aliasing, alignment, accumulator widths and live state. Check that the premises admit legal states. Give every route the same independently designated region. Measure automatic region location separately, retaining its errors.

For an arbitrary state satisfying those premises, each group argument must establish all of the following.

- Identify every logical contribution consumed, including the adjacent pair that crosses a block boundary. Establish order where observable and show that each contribution occurs once.
- Bound every actual read and write, including lookups, scratch and speculative full-width stores. Describe preserved memory outside the allowed effects.
- Relate all incoming and outgoing partial sums, lane contents, counts and carries to the new prefix under the stated width and overflow rules.
- Establish progress, the exact continuation condition from the actual flags and branch, and the meaning of every value needed on the back edge or by cleanup. Distinguish dead values from values recomputed by the consumer.

A local result is conditional on the registered incoming relation. No arm may assume its own intermediate result or strengthen a caller premise. The function argument must establish the premises from the ABI on every entry path, compose the steps, and discharge the actual consumers, tails, zero-length paths, termination, resources and return. Native tests can falsify either claim.

## 32.3 — Construct a small reusable semantics and certificate layer

Use the existing Experiment 30/31 symbolic checkers and Lean proofs as common starting infrastructure. Audit the exact semantics and trust assumptions before extending them. Prefer a modest checked layer in Lean, or a small proof-producing translator whose output is independently checked in Lean, over building a general-purpose new instruction language. Reuse established bitvector libraries where appropriate. Pin their versions, report construction effort, and do not give inherited semantic proofs free credit in whole-system accounting.

### Three kinds of reuse

Keep separate records for instruction meaning, mathematical composition and correspondence to a particular program. For example, a shuffle rule can remain valid when the nibble table changes, while the population-count proof may need repair. Both can survive a register change that invalidates a binding. For each layer record construction, audit, first use, untouched reuse, amendments, failures and dependent receipts rechecked. Attribute shared work once and link it to all beneficiaries.

Use the following stages.

1. **Define instruction effects** on fixed-width registers, flags and memory. Model lane order, signedness, upper-half effects, saturating and wrapping arithmetic, immediate and variable shifts and permutations, and memory access widths. Include aliases and partial writes. Reject unsupported modes. Check meanings against architecture documentation, independent models where available and sampled native executions.
2. **Prove composition rules** for permutations, adjacent differences and population-count reductions over symbolic lanes with explicit side conditions. Supplement the proofs with exhaustive small controls such as the 16 mask rows.
3. **Establish correspondence** between actual decoded operands, registers, memory regions, control-flow edges and logical state. Infer ordinary register roles and loop relations. Allow proposed invariants where inference fails. Check actual lookup addresses and use of the table. Validate bindings against the group interface and establish incoming premises for function claims.
4. **Compose the specification** from prefix and iteration theorems. Check the full domain of the loop continuation, tails and returns, including bounds, write effects, stack, register preservation and caller assumptions.
5. **Issue a receipt** binding the claim, exact linked binary, code, data, relocations, contract, assumptions, decoder and checker versions, and case-specific evidence. Reject stale certificates. Keep common rules distinct from per-binary evidence. Hashes establish identity only.

At each stage explicitly distinguish a proof of an abstract rule from proof that the checker/decoder actually applies it to the right instruction and state. If a fully checked correspondence kernel is too large, deliver a scoped kernel for at least one reusable vector idiom and the remaining trusted symbolic interpreter as a separate outcome. State the trusted base (instruction model, decoding, executable image, Lean, any SMT oracle, memory/ABI premises, extraction or compilation) and exact theorem. Do not claim that a Lean lemma proves x86 hardware or unverified Python. An SMT solver used without checked proof output is a trust assumption. Unknown must never silently become success.

## 32.4 — Negative and positive controls

Build a small independent calibration suite before scoring and keep additional blind mutations in reserve. Cover the following cases.

- valid alternative lane encodings, alternative implementation sequences, unrolling and register renaming,
- swapped lane or half-word, wrong permutation indices, incorrect vector width or upper-lane treatment, shift/reduction and wrap errors,
- incorrect adjacent-word carry or missing final contribution, wrong loop count/branch/tail, off-by-one read/write extent, violation of committed-prefix store contract, wrong ABI state,
- correct local block with incorrect entry or tail, and wrong assumptions supplied to an otherwise correct block,
- unchanged mathematical table with incorrect address or use, invalid or stale certificates, malformed or missing bindings and unsupported instructions.

Controls should be independently classified relative to the **specific claimed scope**. A bad tail need not falsify a local-block theorem. A valid unfamiliar sequence must not be treated as incorrect simply because the checker cannot handle it. Record accepted valid, rejected invalid, unresolved/unknown, false refusals, and any false acceptances separately. Refuse a version with a demonstrated false acceptance within its claim. Preserve the failure and new checker version. Use guarded native oracles, boundary tests, ABI probes and sampled traces to seek counterexamples. Fresh independent review should check both the semantics and its application, including the trust boundaries. Do not tune the checker on reserve faults and then count them as blind successes.

## 32.5 — Matched proof economics

**Run I, R and V as a primary matched comparison on the adjacent-word population-count and reduction idiom.** Require the same group interface on the same linked workers. Carry I and R across the wider corpus. Test V again on the scan where its rules apply. A checked expression alone receives expression credit even if a trusted interpreter establishes the rest of the group.

| Route | Evidence policy | Independent review to measure |
| --- | --- | --- |
| I · Direct | Establish each correspondence directly with existing models. Authors may factor and reuse their work. | New arguments, tools and applications |
| R · Trusted interpreter | Build reusable symbolic instruction and composition rules and apply them to each worker. | Rule implementation, assumptions and new correspondence decisions |
| V · Checked certificates | An untrusted producer supplies a derivation that a small kernel independently checks against the decoded operands, effects and contract. | Kernel and shared model once per version, plus every remaining unchecked obligation |

Hold the binaries, mathematical goals, ordinary tools and public starting models fixed. For R versus V, use the same candidate state and decoded instruction stream on a matched subset. Where possible replay the very same derivation through both. Record any difference in trust or theorem scope. Separately give fresh authors the same unfamiliar loop with and without an existing checked lane rule. Include a familiar lane operation with a changed loop invariant. This isolates the value of the rule from easier state recovery.

Pilot on public cases, then register equal total active budgets, machine caps, release order and checkpoints for three matched independent author blocks where practical. Use separate sessions with only each route's previous work. Charge construction against the same cumulative budget as application. Save the first accepted submission and every miss. If I builds its own reusable library, report the convergence. Keep proof generation separate from checking and reviewed acceptance.

### Audit and review

For the primary comparison, independently audit **all** scored claims and blind controls, withholding route labels where possible. Have the reviewer record time and finding by obligation, including decoding, rule semantics, certificate application, premises, memory effects and handoff. Challenge V with a malformed derivation, omitted instruction, wrong live binding, stale model and correct proof of a different claim. Verify that the kernel binds its conclusion to this worker. Keep trust in extraction and decoding explicit.

For each former review step, identify the check that replaces it and the corresponding negative control. Charge remaining independent work in full. Report actual audit time separately from the cost of a prospective routine workflow that omits mechanically discharged steps. Only claim observed review savings for a workflow actually exercised at comparable assurance. Check freshness on unchanged bytes and premises. Re-audit changed rules and replay every dependent receipt, even on unchanged binaries.

### Common cost ledger for Experiments 32 and 33

Use the same small table per route in both studies. Record measured entries for each worker, change and release in chronological order, with a cumulative total at every checkpoint.

| Cost | Initial construction | New implementation | Changed implementation |
| --- | --- | --- | --- |
| Representation or semantics | Design, implementation, failed designs | Missing operations or extensions | Rule repair and invalidation |
| Implementation authoring | Starter and generator | Fresh source or translation | Edits and regeneration |
| Proof construction | Shared lemmas and tools | Inference, argument and certificate | Rebinding and proof repair |
| Independent review | Model and kernel audit | New arguments and residual premises | Changed rules and uses |
| Compilation and checking | Setup and first build | Build, probes and validation | Rebuild and replay |
| Repair and maintenance | Failed pilots | Failed submissions and diagnosis | Regressions and recovery |

Time route-specific preparation in isolated sessions **before** releasing evaluation cases. Separate common preparation, inherited artefacts and study-only evaluation. Assign each activity to one cost row, including failed work, and avoid charging waits or repairs twice. Keep active seconds, elapsed critical path, available inference usage, CPU, peak memory and launch overhead distinct. Report both a cold start charging measured construction once and marginal use with tools available. Mark unavailable historical costs unknown. Never infer a route's setup cost from an overlapping wall-clock interval.

Compare time to first reviewed result, cumulative effort at equal coverage of the same workers, coverage at equal budgets, open cases at the cap, and marginal effort after each change. Keep expression, group and function outcomes separate. Report any observed crossover and stop the cost curves at the measured horizon.

## 32.6 — Transfer, scaling and implications for optimisation

Freeze each route and score the initial independent cases before giving any feedback. For each miss, record the first blocked obligation and any later blockers. Preallocate separate short repair windows for a missing instruction meaning, a new composition of known operations, an unfamiliar state invariant, and a memory or control-flow obligation. Log the rule changed, its cost and affected earlier receipts. Freeze the repair, replay old controls, then immediately apply it to the next unseen implementation reserved for that change. If no untouched confirmation remains, label the repair diagnostic. Do not use the scan reserve to tune the primary rules before its transfer test.

For one fixed idiom, vary unrolling over 1, 2, 4 and 8 copies where feasible. Keep the contract and arithmetic fixed, inspect actual emitted instruction counts and report collapsed variants. Record certificate generation time, certificate bytes, checking time, peak memory and timeouts against actual instructions and unroll width. Use repeated fresh-process checks with startup reported separately. Flag rapid growth or expression duplication without extrapolating asymptotic behaviour from four points.

Compare fastest tested and fastest eligible choices by deadline, workload class and evidence level using existing paired timing and placement controls. Reuse prior timings only for matching binaries, contracts and inputs. Remeasure changed or close rankings. A local claim supports only a retrospective local-coverage comparison. Report full-function eligibility separately. Defer live search until coverage and latency warrant it.

## 32.7 — Deliverables and decision

Retain under `experiments/32-vector-semantics/` the frozen contracts, corpus/splits and exact binary identities, semantics definitions and checked rules, statement of trusted components, inference and certificate code, negative/positive controls, independent reviews, cost and coverage ledgers, proof failures, raw checks and reproduction instructions. Include the transfer matrix, scaling measurements, obligation-level audit, and separate cumulative curves for construction, checking and review at equal claims and coverage. Publish reusable rules and representative unsupported operations, not just successful receipts.

The hypothesis has support if a modest audited/checked library reliably establishes the same or stronger claims on independently produced implementations with lower observed cumulative effort or substantially lower marginal/review effort over the observed sequence. If direct agents naturally build equally effective reusable machinery, if verification covers too little of the portfolio, or if the checked kernel simply shifts expensive work into semantics development, state that clearly. Identify which investment is worthwhile (instruction semantics, automatic state recovery, proof certificates, or a different representation). Do not require a general machine-language design to obtain a useful negative result.

Pass the frozen rules and ledger to [Experiment 33](experiment-33-predictable-lowering.md). Keep its reserved implementations unseen throughout this study.
