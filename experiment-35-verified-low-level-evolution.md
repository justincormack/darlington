# Experiment 35 — Evolving verified low-level implementations

**Can agents develop and continually improve machine-level implementations effectively if the semantic structure of the program is maintained separately in Lean?**

[Doppio](https://leanprover.github.io/doppio/) is a particularly relevant example: agents developed an x86-64 Lean proof checker directly in assembly, relating the executable to a separate Lean algorithmic model and that model to con-leche's reference checker. Their workload-directed improvements included a zero-row shortcut in multiword multiplication; the [corresponding Lean lemmas](https://github.com/leanprover/doppio/blob/release-20261224/ConLecheX86/F2/Prove/Nat/MulZero.lean) establish that a zero row and a sequence of zero rows leave the product unchanged. Their guarantee is about acceptance under stated assumptions, not unrestricted equivalence or termination. We want to test the economics of a similar development workflow, not reproduce Doppio or its benchmark.

[Experiment 21](experiments/21-verified-development/report.md) examined cumulative verification costs; [Experiment 27](experiments/27-representation-optimisation/report.md) compared optimisation in Rust, LLVM IR and assembly; [Experiments 29–32](experiments/29-portable-verification/report.md) explored reusable proof infrastructure and the cost of establishing correspondence. [Experiment 33](experiments/33-predictable-lowering/report.md) found that a flat representation could reduce middle-end effort but was not necessarily cheaper to maintain or verify. [Experiment 34](experiments/34-applicability/report.md) distinguished discovering a useful optimisation from establishing and checking its applicability.

The new question is whether a sufficiently useful external semantic model can substitute for abstractions in the implementation language over an evolving, multi-function codebase. Assembly is not assumed to be superior, nor is a formal proof of a detached algorithm assumed to establish correctness of an executable.

## 35.1 — Hypotheses and outcomes

1. Agents can maintain an explicitly optimised assembly implementation with separate machine-checked semantic abstractions at competitive total cost.
2. Stable intermediate models, representation invariants and routine contracts localise proof repair across substantial changes, and their construction costs amortise over successive tasks.
3. The freedom to change layouts, algorithms and instructions together may yield better performance or more predictable code generation than conventional source and its compiler, but may also incur greater proof and implementation costs.
4. Language-level types or enforced low-level contracts may reduce invalid attempts and repair effort relative to external proofs alone. This is a follow-up question, not a reason to build a language before testing the first two routes.

Primary outcomes: cumulative cost to complete the same sequence of accepted changes; performance of the best accepted version at equal cumulative budget; and the cost and locality of maintaining the correctness evidence. Report both development cost including initial infrastructure and marginal cost with that infrastructure available.

## 35.2 — A small multiword arithmetic library

Use a deliberately bounded but nontrivial unsigned multiple-precision arithmetic library. Start with an external mathematical specification over natural numbers and a native common harness. Implement comparison, normalisation, addition, subtraction (explicit underflow policy), and multiplication. Include at least one composed operation or client using multiple routines. The library should have a coherent representation, not be an unrelated collection of assembly kernels.

For feasibility, start with caller-owned buffers and explicit lengths/capacities, e.g. a few to a few dozen 64-bit limbs. Avoid a general allocator, OS modelling and full arbitrary-precision package. Allow logical length to vary and permit larger inputs up to the documented capacity. Specify exact overflow/insufficient-capacity behaviour, canonical zero, alias permissions, which input/output and scratch memory may be touched, and what happens on errors. Start with nonoverlapping inputs and output if that simplifies the proof; a later task may relax this restriction. Internally, representation and scratch layout are implementation choices, not part of the public mathematical contract.

Use the same externally visible API, capacity and error policy for both routes, with a shared adapter if needed; count adapter and conversion work in the end-to-end benchmark. Keep arithmetic semantics and resource requirements fixed except for explicitly announced changes. A fixed small capacity must not be used as justification for enumerating the input space or replacing the actual machine proof with tests.

Include ordinary dense operands, short/long and unequal lengths, carry and borrow chains, zero and small values, powers of two and sparse words, and compositions in which intermediate lengths and encodings matter. Include valid boundary cases and invalid requests covered by the API. Use reproducible seeded generators, independent mathematical oracles and an independently prepared test corpus. Freeze distinct development and held-out workload distributions before scored work. Do not prescribe the zero-row optimisation or other winning strategies to workers.

## 35.3 — Two primary environments

### A. Rust with Lean specification and verification

Use ordinary Rust, explicit source-level optimisations, library functions/intrinsics and the standard compiler. Agents may write and retain intermediate Lean models, invariants and checked transformation lemmas; do not artificially deny them abstractions available to B. Use a fixed conventional optimised build as a control, and allow explicit compiler choices if they are tracked and charged.

Investigate an existing practical path to proving the relevant Rust operations against the common mathematical contract. At minimum, try to check the actual source semantics, rather than simply proving properties of a hand-written model. Where necessary restrict the source subset for the pilot and record the restrictions. A Rust model plus differential tests is a weaker assurance level, not proof of implementation equivalence. Do not assume rustc or LLVM are verified.

### B. Assembly with separate checked semantic structure

Use x86-64 assembly for the arithmetic implementation, with Lean for semantic model, representation predicates, routine contracts, and the proof relating machine operations to those contracts. Use existing machine-verification infrastructure if feasible: investigate [Doppio's proof architecture](https://github.com/leanprover/doppio/blob/release-20261224/PROOFS.md), its Kraken instruction model and its approach to instruction decoding and local routine proofs. Pin the versions and record assumptions. Existing equivalent infrastructure is acceptable; do not rebuild a full processor semantics or port the proof checker.

The intended layers are:

- External natural-number specification and observable API contract.
- Implementation-independent properties and representation abstractions where useful.
- Algorithmic Lean model (possibly multiple levels, with explicit state and memory effects).
- Assembly, with contracts for entry, return, memory, register clobbering and inter-routine calls.
- Assembled and linked executable, including checked correspondence to the actual instruction bytes where feasible.

Agents can change or refactor intermediate models and contracts as they learn. They need not imitate the reference algorithm. They may use existing automation, introduce local proof tools, or generate selected assembly from macros or small explicit templates; charge that work and distinguish these changes from direct assembly. The primary arm should not silently become a full optimising compiler.

### C. Typed low-level representation (conditional extension)

Only start C if the pilot/core study identifies a useful recurring cost that embedded types or checked construction might remove. Use a small typed representation of machine-level routines, possibly embedded in Lean, with explicit operations and a thin deterministic lowering. Examples include checked register roles, bounds, ownership/aliasing, layout and calling conventions. Prefer reusing B's machine semantics, contracts, proofs and code generation conventions.

Do not design a general-purpose language. First compare B and C on matched routines and edits (and where possible identical machine bytes), with the same theorem, proof resources and benchmark. Measure which failures are prevented during construction, which proof obligations remain, and the setup/maintenance cost of the representation. Test one nontrivial optimisation that the chosen abstractions might make awkward. Only then consider the entire evolution sequence.

## 35.4 — Pilot and assurance gate

Before the main run, establish a shared minimal harness and prove the correctness of at least one complete routine in each route, preferably variable-length addition with carry propagation and bounds. Include return, output and memory effects, not just a verified arithmetic identity. Try linking a verified routine into the native harness with checked correspondence and exercise at least one proof-preserving implementation edit. Check proof dependencies and audit representative failure cases (e.g. wrong carry, off-by-one store, omitted normalisation, ABI corruption).

Report assurance independently of language:

| Level | Evidence |
| --- | --- |
| T | Native testing against independent oracle and resource/ABI checks |
| M | Machine-checked theorem about mathematical or algorithmic model |
| S | Checked proof connecting actual implementation source/instruction semantics to its contract |
| B | Checked connection from the exact executed machine bytes to the proved implementation, with explicit linking/ABI/environment assumptions |

These are distinct components of the assurance record, not interchangeable labels; list which are established for each routine and the whole composed API. Record termination/totality on valid calls separately from partial correctness, memory safety and frame properties. Disallow gaps such as unproved bridge assumptions, sorry, unreviewed axioms, silently weakened preconditions, or tests substituted for proof. Document all trusted components, tool assumptions, and any gaps; bind evidence to commit and executable or routine bytes. If only routine bytes are covered, say so. Negative controls should actually fail the relevant check.

Set an explicit pilot and total budget before starting. As a suggested starting bound, allow up to 90 minutes of agent work per primary route for the pilot, plus shared setup recorded separately; revise the scope before the main study if necessary. Prefer reducing the supported capacity/operation set over weakening the theorem unnoticed. Reuse existing Darlington infrastructure where it helps, but account for it as inherited infrastructure.

If comparable implementation-level assurance is not feasible for A and B within the pilot budget, maintain separate comparisons: common tested development and performance outcomes; proof costs and verified coverage at each achieved assurance level. If B cannot establish a meaningful machine-level correspondence, report the feasibility result and stop or revise the study rather than claiming to evaluate a Doppio-style verified workflow. Do not count a more strongly verified route as a failure merely because it undertakes extra obligations.

## 35.5 — Sequential development and improvement

Prepare a frozen task sequence before starting the scored rounds. The following is the intended sequence; adapt it to the pilot, preserving a workload-only change, an operation addition, a representation change, and a changed caller requirement. Each worker sees only the current task, existing artifacts and allowed measurements. Hold future task packets and scoring workloads outside worker access until appropriate. Give both arms the same external specifications, acceptance tests, profiling capabilities, target and budgets. Where feasible start multiple independent paired runs from equivalent starter states and counterbalance ordering. Do not share worker discoveries across arms during the experiment.

| Round | Task and purpose |
| --- | --- |
| 1 | Establish the baseline library and composed client with checked contracts. Charge the construction of worker-specific models and proofs here. |
| 2 | Profile and improve a representative workload. Workers choose strategies. |
| 3 | Reveal a substantially different workload regime, requiring re-evaluation rather than automatically retaining the previous optimisation. Measure retained performance on the old regime too. |
| 4 | Add a new useful operation (e.g. multiply-add or shift) involving existing arithmetic and representation invariants. |
| 5 | Investigate an alternative internal representation or storage policy (e.g. lazy length, small-value path or a different limb encoding). Keep external semantics fixed; explore and measure before choosing whether to retain it. |
| 6 | Improve a composed client across routine boundaries, e.g. avoiding repeated normalisation, copying or temporary materialisation. Preserve the public contracts or establish explicit internal contracts. |
| 7 | Change an interface/caller requirement, e.g. support exact input/output aliasing for addition while leaving forbidden partial overlaps unchanged, with defined capacity behaviour. Check which previous refinements and proofs remain valid. |

For optimisation tasks, use a common time/effort cap, and allow a correctly justified no-change outcome. For mandatory features, score acceptance by a common deadline; an unresolved proof or failed test is not a delivered verified feature. Keep the last valid version and separately retain failed or unverified candidates for analysis. Do not let an early failed round disappear: report its effect on the sequence; if continuing from a repaired checkpoint, charge the repair and mark the intervention. Retain alternative implementations if useful, but do not require an elaborate artifact database.

Pilot one end-to-end edit across the proof boundary before committing to the full sequence. A minimum useful scored study is one paired trajectory through the baseline and at least four distinct changes (including workload shift, new functionality and a changed representation or caller contract), with independent replication of important rounds. Prefer two or three full paired trajectories if resources allow. Use the same model versions, reasoning budgets, tools and time limits; log actual tokens, wall time and interventions. Separate elapsed time from aggregate work if parallelism is used.

## 35.6 — Proof locality and the value of separating representations

For every accepted or attempted change, identify which semantic claims survive, which become stale, which must be generalised and which require new arguments. Track the actual checked artifacts, not just a count of edited lines.

Distinguish:

- External specification and client-visible contract.
- Mathematical lemmas.
- Representation invariant and encoding/decoding relation.
- Algorithmic state transition and local invariants.
- Inter-routine safety, frame and resource contracts.
- Instruction-level correspondence and executable-byte checks.

Record the dependency paths through these layers and classify changes as unchanged/rechecked, modified/reproved, replaced, or no longer applicable. Measure proof repair time and evidence reuse (including dependencies reused without source changes), number and nature of caller obligations affected, and time for checking separately from establishing applicability/correspondence. A large automatic replay is not necessarily expensive; a one-line invariant change may be.

For a representative profitable edit, if budget permits, fork B from the same verified checkpoint. Compare retaining the established intermediate model/contracts with deriving a direct proof against the external contract using the same semantics and existing mathematical lemma library. Give matched workers the same target implementation first (proof maintenance isolated), and then optionally the same open optimisation task. Charge new proof work, inherited model construction and shared infrastructure separately. This tests whether the separate model itself helps, rather than attributing everything about B to that model. A direct route may introduce useful abstractions if needed; record them rather than forbidding normal proof engineering.

Where the proof structure is obstructing change, allow refactoring it explicitly. Record the price of the refactor and whether it pays back in later tasks. Do not use theorem counts or proof LOC alone as evidence of amortisation.

## 35.7 — Measurement

- **Delivery:** pass/fail and strongest established assurance per task, including test failures, semantic counterexamples, proof and correspondence failures, unsupported instructions and resource violations. Independently review theorems and their preconditions against the same API contract.
- **Effort:** common and route-specific setup, implementation, understanding/profiling/search, model and proof development, proof repair, tool construction, assistance, generation/assembly/linking and proof checking. If allocation is ambiguous, report bounds instead of inventing precision. Report both wall time and aggregate agent time/tokens (and monetary cost if known).
- **Exploration:** attempted distinct strategies and local refinements, invalid and abandoned candidates, accepted improvements per unit effort. Log best tested versus best verified versions separately; compare feasible performance frontiers at matched budgets and matched assurance.
- **Performance:** end-to-end elapsed time or cycles, instructions, code size, scratch and allocation costs, and workload-specific performance. Use the same host/target features, harness and input streams; control affinity and frequency where practical, randomise measurement order, repeat and report dispersion. Include adapters, dispatch, allocation, normalisation and fallbacks where applicable; show isolated routine timings as diagnostics only. Track the preceding workload, new workload and held-out workload at each delivered checkpoint.
- **Generation:** clean and incremental compile/assemble/link time and proof checking time, kept separate; identify expensive dependencies or analyses. This is not primarily a compile-speed experiment.
- **Durability:** retained gains after changes, total time at fixed delivery, delivered functionality and performance at fixed budget, and the observed costs of keeping alternative implementations and their evidence current.

Freeze a material improvement margin based on pilot noise before scored performance comparisons. Include all failed runs and account for differences in proof strength and maturity of toolchains. A comparison of A and B bundles language, tooling and proof strategy; it does not by itself isolate the causal effect of types, assembly or verification. Use the matched proof-locality fork and optional C to narrow those questions. Do not generalise from a few kernels to arbitrary applications.

## 35.8 — Deliverables and decisions

Put the study in `experiments/35-verified-low-level-evolution/` with a report, reproducible harness, pinned dependencies, source and proof artifacts, build/verification commands, task and workload manifests, per-round checkpoints, measured results and attempt/effort records. Preserve enough provenance to identify exactly what was tested and proved. Update the README when results are available. Report feasibility/pilot results even if the full experiment is blocked.

The report should answer:

1. At comparable assurance, is the assembly-plus-Lean workflow competitive with the Rust route in cumulative cost and achieved performance? What can be concluded when the assurance differs?
2. Does a separate semantic model pay for itself, and in which kinds of change? Where does the proof repair propagate?
3. Which optimisations benefit from explicit control, and which require enough extra work to negate that benefit?
4. Do external contracts convey useful abstractions to agents, or is a persistent typed implementation representation needed? Which concrete pain points would justify C?
5. What is the smallest useful next experiment: more independent evolution trajectories, a typed low-level arm, or a second machine target reusing the semantic proof layers?

A potential Arm64 port is a later extension to test the portability of those layers, once the core experiment has delivered meaningful machine correspondence on x86-64. The goal is not to show that every program should be written in assembly, but to measure whether separate verified representations make low-level implementations a sustainable artifact of agent-driven development and improvement.
