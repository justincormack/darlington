# Darlington — Program representation, optimisation and verification

Darlington is an experimental research project about how software should be represented, improved and verified when development is increasingly performed by language models.

Its starting point is the functional program transformation tradition, including John Darlington's work on deriving efficient programs from simple, obviously correct specifications. That tradition suggests a division of labour: express the intended computation clearly, establish its properties, and derive efficient implementations through transformations.

Agents change the economics of this approach. They can understand and modify highly optimised code, explore alternative implementations and use considerable computation to establish correctness. We should not assume that the representations or development workflows best suited to humans are also best suited to agents.

**Our central question is which representations and development processes make it possible to build, optimise, verify and maintain software most effectively, with as much control over performance as is useful.**

We are interested in an environment for continuing software improvement, not simply an optimisation compiler. Runtime observations should help direct investigation towards the parts of a system that matter; the resulting knowledge should accumulate when it is useful to future work.

## What we have learned so far

The first nineteen experiments explored Lean, Rust, OCaml/OxCaml, source-level transformations, compiler settings, runtime profiling, implementation selection, software evolution and agent maintenance.

Several conclusions motivate a change in research emphasis:

- Ordinary source is a very effective place to express many optimisations. Experiment 10 reconstructed consequential compiler decisions in Rust, sometimes improving on the compiler's result. There was no demonstrated need for persistent derived assembly or IR in those cases. But this does not establish that source is the best representation for agents, nor that it can capture every useful low-level decision.
- Source improvements and conventional compiler optimisation are often complementary. Reducing compiler work is an interesting possibility, not the defining objective.
- Types, interfaces and explicit properties matter. In OxCaml, stronger interfaces prevented escaping views and stale handle use, while unboxed results preserved representation across a module boundary. Some of the stronger guarantees had no additional instruction-level cost.
- Runtime evidence can redirect optimisation effort. In ripgrep, eliminating unnecessary path resolution and matcher construction mattered more than optimising the anticipated formatting costs; in Pelikan, elapsed-time behaviour and controlled experiments revealed a socket-policy trade-off that CPU profiles alone did not explain.
- Performance observations can be highly context dependent. Instruction placement, allocator behaviour, file populations, arrival order and duration changed implementation rankings even when the apparent computation was otherwise unchanged.
- Maintaining separate alternatives, extensive historical records or preloaded proofs did not consistently improve the measured agent maintenance outcomes. Simple Git history, source, tests and comparable reference implementations often sufficed. The maintenance studies were small and success rates were already high; they do not establish that proofs or historical knowledge lack value.

[Experiment 20](experiments/20-intermediate-representations/report.md) required mechanically checked Lean proofs. All 48 sessions succeeded. For the ring queue, supplying checked intermediate proofs alongside their statements cut mean time to first success from 36.2 to 23.1 seconds. Agents reused the queue invariant proof in every such session. Compaction showed smaller gains and packed queries showed none. The study measured reuse of existing material and left its lifetime cost open.

[Experiment 21](experiments/21-verified-development/report.md) charged initial proof construction across 16 queue histories. When both verified branches existed, integrating them took 34.9 seconds on average against 73.1 seconds for a combined change from the baseline. Building both branches solely for the endpoint cost more. Over six deliveries, verified derivation took longer than direct verification in all four blocks despite extensive proof reuse.

[Experiment 22](experiments/22-verified-optimisation-search/report.md) compared 24 five-minute optimisation searches in Lean. The verified family workflow explored 210 distinct workers across six sessions, against 79 with individual verification. Selective and hybrid searches found the fastest compaction designs by choosing between two algorithms at runtime. All twelve compaction finalists retained about twenty times the baseline array capacity on sparse inputs. Extra search coverage alone did not reliably improve the final choice.

[Experiment 23](experiments/23-property-discovery/report.md) compared 69 fresh searches with different evidence from compaction. Giving agents a previous winner and proof reduced median final runtime by 31% on changed compaction and 13% on run-length encoding compared with starter-only searches. Stable partition remained unresolved. Neither sampled resource rule triggered during search. Reordering the same runs later exposed a storage failure in all three adaptive encoders from the previous-winner group.

[Experiment 24](experiments/24-typed-low-level/report.md) tested copying and retained capacity across 18 Lean maintenance sessions. Every session passed the frozen tests. Giving the caller one extra slot beyond the output budget then broke a finalist's storage guarantee without changing any input value. A caller-side capacity check preserved the fast path on ordinary inputs. Lean proved the arithmetic bounds under explicit assumptions about allocation and ownership. Connecting those assumptions to native code still required inspection and testing.

[Experiment 25](experiments/25-verified-exploration/report.md) checked 200 segmented scan definitions that lowered to 100 distinct native computations. Four choices per campaign matched the eager portfolio. Unrestricted searches met the performance and resource targets on 20 of 21 decisions, compared with 12 for each dense workflow. Batching made repeated checks inexpensive. The choice of implementation still mattered more than the size of the verified collection.

[Experiment 26](experiments/26-diversity-density/report.md) found that all four compiler levels would have discarded a hash table that became competitive after local refinement. Given the same starting portfolio, local agents beat fixed parameter tuning in all six blocks. Unrestricted search from scratch achieved lower median times than the fixed hybrid on both tasks. Reusing the same small index for 128 batches exposed work that two agents had moved into every query.

[Experiment 27](experiments/27-representation-optimisation/report.md) compared Rust, LLVM IR and assembly on compaction and bitmap queries. All 48 final choices improved on their own starting implementations. The results gave little support to a general rule of discovering in Rust and refining in assembly. Live register checks changed what agents wrote. No spontaneous preservation failure occurred, so the prevention benefit remains open.

[Experiment 28](experiments/28-compiler-decomposition/report.md) found that explicit SIMD often displaced automatic vectorisation while increasing the value of inlining, cleanup and optimising register allocation. Two builds passed output checks but exceeded the stack budget after inlining without cleanup. All six finalists with pass control beat their paired inspection-only finalists on worst-class time. Their source changes also qualified under full optimisation.

[Experiment 29](experiments/29-portable-verification/report.md) found that all 45 compaction maintenance proofs reused earlier theorems. Direct authors created reusable lemmas and finished first in all three matched blocks. A single proof covered the table contents in 46 packed binaries. The original instruction checker could not establish how any of those loops used its table.

[Experiment 30](experiments/30-machine-code-correspondence/report.md) found that all six checkers established the local claim on six of seven held-out compaction loops. Template and data-flow authors converged on similar symbolic checks. The shared miss came from one unfamiliar loop counter. A separate repair recovered all three related implementations. Checking entry, cleanup and return added three to five minutes of author work per fixed example.

[Experiment 31](experiments/31-producer-evidence/report.md) found that one producer-supplied counter equation survived register renaming and improved automatic coverage. With manual repair, both approaches established the same 11 of 16 intended builds at similar cost. A small inference rule recovered the counter after exposure. Independent review took most of the time on successful deliveries.

[Experiment 32](experiments/32-vector-semantics/report.md) checked the vector lane equations in both Rust loops left open by Experiment 31. All seven new implementations accumulated part of the count in bit planes. The frozen checker covered none of their complete groups. An independently reviewed counter argument recovered two assembly loops after inspection. How a loop represents the running total and where it starts mattered as much as the individual instructions.

[Experiment 33](experiments/33-predictable-lowering/report.md) found that independently written flat LLVM IR met the reduced-pipeline target on all three tasks and all 18 ordinary edits. It took more work to write and change, with no clear saving in correspondence effort. Changing only the order of a worker and its helper reversed all six timing verdicts in a separate layout test.

[Experiment 34](experiments/34-applicability/report.md) found that following hidden caller facts recovered four of five useful changes missed by a narrow automatic pass. Following a kernel alias recovered the fifth. An independent automatic implementation found all ten targets in the bounded caller language, cutting linked workload time by 31–32%.

[Experiment 35](experiments/35-verified-low-level-evolution/report.md) found that retained Lean evidence shortened recovery of a starting theorem, with no recurring saving from the full model over helper contracts in two edits. Rust and assembly remained within 5% on a bounded polynomial client. Making carry explicit in the machine checker recovered six of seven unresolved alternatives without changing their code.

[Experiment 36](experiments/36-portability/report.md) found that adding Arm64 to a repeated caller edit cost 39–41% extra in Rust and 70–73% in separate assembly. Shared arithmetic proofs and an extended checker covered all four initial addition workers on both targets. The later Rust intrinsic still lacked an AMD64 machine proof. On native AMD64 and Arm64 the worst final time ratio to each host’s Rust reference was 0.615 for separate assembly and 1.044 for the Rust history.

These results establish useful mechanisms and constraints, but leave harder questions open.

## 1. Which program representations are best for agents?

There is a continuum from abstract specification to final machine code:

```text
Mathematical specification
            |
High-level executable reference
            |
Idiomatic implementation
            |
Explicitly optimised source
            |
Typed machine-oriented representation / IR
            |
Optimised assembly
```

These are not necessarily successive products of one compiler. Each could be the primary or derived representation used for a particular activity.

Historically we have associated higher abstraction with easier reasoning and lower abstraction with greater performance control. It is not clear how this trade-off changes when an agent performs the work. A very abstract representation may itself be difficult to interpret. A concrete, highly optimised implementation may be quite easy for an agent to modify locally. Conversely, reducing a program to assembly can discard important relationships between values, functions and modules.

We want to measure which representations work best for:

- Understanding a computation and identifying its invariants.
- Implementing semantic changes and debugging.
- Discovering and applying optimisations.
- Establishing correctness.
- Generating efficient executable code.
- Maintaining and adapting implementations across revisions, workloads and targets.

There may be different optima for different activities. We should compare agents working directly in a representation with agents free to translate to another form.

### Types and low-level control

A major reason to prefer a typed language to arbitrary assembly is not merely readability. Types and checked properties constrain the solutions an agent can produce. They can enforce important correctness requirements independently of the agent's reasoning.

Could a machine-oriented representation retain this advantage while providing much more precise control over implementation?

Relevant properties include:

- Integer widths, ranges, overflow semantics and vector types.
- Memory extents, alignment, ownership, lifetimes and aliasing.
- Data layout, calling conventions and module contracts.
- Resource properties such as allocation, copying and stack usage.
- Explicit instruction selection, scheduling and register constraints where useful.

Many of these properties need not have a runtime representation. A low-level programme could retain symbolic structure, types and proof obligations even when the final executable does not.

Historical typed assembly languages and more recent work such as [Jasmin](https://jasmin-lang.readthedocs.io/en/stable/) provide relevant precedents. We are interested in how these ideas work in an agent-oriented development environment, not committed to inventing a new general-purpose language.

One useful comparison is between unannotated assembly, assembly with explanatory symbolic information, and a typed low-level representation with independently enforced guarantees. This separates the value of additional context from the value of mechanically constraining implementations.

## 2. Explicit optimisation decisions and controlled code generation

There are several ways to retain an optimisation:

- Replace the original implementation with its transformed source.
- Keep a separate derived implementation.
- Attach properties, annotations and constraints to an implementation.
- Record an explicit transformation or sequence of transformations.
- Retain a lower-level representation or compiled artefact.

We do not yet know which of these is most effective at different levels of abstraction.

Annotations are particularly interesting as a possible mechanism for gradual improvement. We should distinguish their meanings:

| Kind | Example |
| --- | --- |
| Semantic property | An input is aligned, or an operation is associative |
| Optimisation preference | A call site is hot and should preferably be inlined |
| Implementation constraint | A function must not allocate, or a loop must not spill |
| Transformation directive | Specialise a function, fuse traversals, or unroll a particular loop |
| Explicit implementation choice | Use a particular vector operation, layout or calling convention |

A property needs a justification. A preference may be ignored. A constraint should be checked. A directive should have a clear outcome or report failure. These must not be confused.

The aim is not to annotate everything. Most code can leave implementation choices to ordinary compilers. A small number of important regions might benefit from progressively more explicit control, including decisions normally made late by a backend.

A difficulty is how to refer to an operation that only exists after other transformations. A high-level loop may be split, fused, unrolled or vectorised before a register-allocation decision becomes meaningful. Stable symbolic references, semantic matching, and handles produced by transformations are possible approaches. The [MLIR Transform dialect](https://mlir.llvm.org/docs/Dialects/Transform/) is a useful existing example of programmable transformation control.

An explicit transformation sequence may itself be more fragile or harder to maintain than its result. This is a question for experiments, not an assumption about the architecture.

### Compilation as generation, not repeated discovery?

Conventional compilers make extensive use of heuristics. Their sequencing and interaction of transformations are not necessarily optimal for a given workload or machine. We should use compiler output as a source of useful implementations and optimisation knowledge, but not assume that reproducing it is the final goal.

We want to compare:

1. Conventional optimising compilation.
2. Explicitly transformed source.
3. Annotated or constrained source.
4. Stored transformation recipes.
5. Typed lower-level or machine-specific implementations.

Can we generate comparably efficient code rapidly from a useful representation, without repeating analyses and searches whose outcomes are already known? How much control is available before it becomes simpler to retain the generated representation itself? How much do we benefit from leaving decisions to the usual backend?

We will measure both generation cost and executable quality. Register allocation and scheduling need not be replaced simply to move high-level optimisation out of the compiler. But precise control or alternative choices may be valuable in selected cases.

Fast development builds remain desirable. Faster compilation alone is not the criterion for whether a representation is useful.

## 3. Verification, invariants and verified derivation

The original Darlington hypothesis is especially interesting in a formal development environment.

An intentionally simple specification can make the intended computation and its fundamental properties conspicuous. Optimisation may introduce intermediate state, mutation, ownership obligations, ordering constraints, vector masks and boundary handling that distract from those properties.

Does this make a direct proof of the optimised implementation harder? Is establishing equivalence through a series of local transformations more effective? Or are agents sufficiently capable of discovering invariants retrospectively that starting with optimised code is as effective?

These are separate empirical questions. They may depend on the verification technology and the computation.

Compare several workflows:

- **Direct verification:** write an efficient implementation and prove it satisfies an independently specified contract.
- **Reference and equivalence:** establish a simple reference, optimise independently, then prove equivalence.
- **Verified derivation:** construct an efficient implementation through correctness-preserving transformations, discharging the relevant conditions at each step.
- **Retrospective abstraction:** start from efficient code, discover useful abstractions and invariants, and establish its correctness.

We should measure the total work of producing the implementation and its evidence, not give one workflow a free, already verified reference or transformation library. Distinguish initial infrastructure costs from marginal costs of reuse. Use common external correctness requirements and comparable performance targets. Revisit the proofs after meaningful changes to the specification.

### Full verification as a research setting

Much of the initial research used Lean models and executable oracles alongside ordinary Rust implementations. This is a useful gradual assurance workflow, but it is not a proof of correspondence to the actual compiled implementation.

The stronger hypothesis may be better tested in a development environment where the entire computation is amenable to formal reasoning. We want to investigate full Lean development and verification flows, including verified refinement towards imperative and machine-oriented implementations, and where feasible checked correspondence to assembly.

Lean is a natural initial environment for specifying semantics, defining typed representations, expressing transformations and checking the resulting proofs. We do not assume that its ordinary compiler is verified down to machine code or that proving a model automatically proves a Rust implementation.

A small embedded machine-oriented language, verified transformations and a restricted target instruction semantics may be sufficient for an initial experiment. Do not build a complete compiler before demonstrating that this approach has value. Where suitable, reuse existing verification tools, semantics and verified compilation mechanisms.

Keep the assurance claim precise: tests, proved model properties, source proofs, checked transformation steps, verified compilation and direct machine-code verification establish different things. State trusted assumptions and boundaries explicitly.

Full verification is an important research condition, not a requirement for every practical application of Darlington. Gradual verification of existing code remains useful and is a separate question.

## 4. Optimisation search and cumulative knowledge

Previous experiments usually examined a few plausible alternatives and retained a successful implementation. This is a sparse description of the optimisation space, and may help explain why historical records have provided inconclusive benefits to agents.

A winning implementation tells us relatively little about the surrounding space of possible improvements.

For selected computations, we want to explore a much denser set of alternatives:

- Algorithm and data representation changes.
- Specialisation, fusion, traversal and allocation strategies.
- Unrolling, vectorisation, dependency chains and machine-specific operations.
- Interactions among transformations and compiler choices.
- Workload and target conditions that change the preferred outcome.

The goal is not exhaustive search over arbitrary programs. Use well-defined, bounded spaces where useful; distinguish equivalent and invalid transformations; allocate effort adaptively. Compare systematic search, sampled alternatives, compiler-derived candidates, agent-directed exploration and model-guided search.

A useful record might describe a performance landscape rather than just one winning variant: where benefits saturate, where interactions matter, which alternatives are near-equivalent, what was unsuccessful, and which costs or constraints dominate.

Can agents exploit this richer knowledge to find good new implementations more efficiently? Can they transfer it to a new version or related computation? Does historical information discourage further useful exploration?

Measure search quality as a function of the effort expended, against the best observed alternatives in a bounded space. Hold out workloads, targets and changes. Include the cost of collecting, retaining, retrieving and revalidating the evidence. A larger historical record is worthwhile only if it improves outcomes.

## 5. The continuing improvement environment

The longer-term aim remains a workflow that repeatedly connects development, runtime behaviour and improvement.

- Observe behaviour in benchmarks and deployments: time, resource use, waiting, workload characteristics and changes in operational state.
- Use those observations to decide which investigations are worth undertaking.
- Explore candidate implementations and establish their correctness.
- Choose and retain implementations, transformations or constraints where they have demonstrated value.
- Revisit decisions when relevant semantics, workloads, targets or objectives change.

A performance regularity is not a correctness property. A proof can remain valid while its implementation ceases to be the best choice. A workload summary may remain useful after a particular compiler profile is stale. Compilation, linking and code layout are distinct activities that can use ordinary compiler tools, PGO or post-link optimisation where useful.

Select an implementation at the earliest appropriate point, subject to its correctness conditions and measured applicability. Selection may be static, a deployment setting, a connection-level choice, or an input-dependent runtime decision. Price its cost and the cost of keeping alternatives ready.

The initial experiments provide little evidence for a mandatory optimisation database or elaborate variant management system. Ordinary source, tests, Git history, reproducible benchmarks and concise decision records remain good defaults. Keep additional artefacts only when they serve a demonstrated research or engineering need.

## Research programme

[Software improvement at scale](research-programme-scale.md) follows one evolving application. [Experiment 37](experiments/37-system-baseline/report.md) established redb as the shared system. All four workers independently prioritised fixed-width search. None of their first checkpoints met the 5% saving target. The accepted implementation reduced weighted lifecycle CPU cost by 19.0% on fresh populations after further changes to page handling and range traversal. Providing profiles up front had mixed results across two matched pairs. See the [original plan](experiment-37-system-baseline.md) and [reproducible baseline](experiments/37-system-baseline/README.md).

The earlier three research streams remain relevant; the scale-focused programme will investigate them principally within a shared, evolving application:

| Stream | Question | Experimental approach |
| --- | --- | --- |
| Program representation | Is there an optimal abstraction level for agents, and can types survive to very low levels? | Compare common computations in abstract, idiomatic, optimised, typed low-level and assembly representations across development, understanding, optimisation and maintenance tasks. |
| Explicit control and verified development | Can annotations, transformations and typed implementations provide efficient generation and stronger correctness guarantees? Does starting from an obvious specification help? | Compare explicit derivation and direct implementation/verification, including representation changes and checked lowerings. Explore different degrees of control rather than committing to one language or compiler. |
| Optimisation search | Which optimisation discoveries help agents solve related problems within a fixed budget? | Compare reuse of implementations, measurements, explanations and properties. Measure the benefit and cost of checking and enforcing constraints during search. |

Use a common collection of moderately complex computations where practical. Include meaningful representation changes, imperative state, resource properties and nontrivial correctness conditions. Kernels are useful for isolating mechanisms, but add multi-component tasks to test modularity and maintenance. Avoid benchmarks so easy that all agents succeed without engaging with the representation or evidence.

Experiments should report:

- Correctness success and precise strength of guarantees.
- Performance, code size, memory use and other relevant operational costs.
- Effort of understanding, implementation, proof, discovery, generation and maintenance.
- The effects of source, workload and target changes.
- Negative results, failed searches and unexplained variability.

Use independent agents or repeated trials where relevant, common contracts and held-out evaluation, recorded toolchains and workloads, reproducible source and binary identities, and explicit uncertainty. Distinguish setup from marginal cost. Do not infer broad agent preferences or performance laws from a small number of successful cases.

### Languages and tools

The earlier research began with executable Lean and its C output, then expanded to Rust and OCaml/OxCaml. These remain useful complementary environments.

- **Lean:** formal specifications, full verification, executable semantics, metaprogramming and verified derivation.
- **Rust:** practical software, a rich type and ownership system, explicit machine primitives and existing compiler infrastructure.
- **OCaml/OxCaml:** functional representations, modular interfaces and enforceable locality, uniqueness and allocation properties.
- **IR and machine-oriented languages:** study explicitly controlled lowering, typed low-level representations, compiler decisions and machine-code correspondence.

The programme is not tied to one implementation language. The critical question is which combinations of representations, guarantees and mechanisms work well.

### Verification and representation experiments

1. [20 — Intermediate representations and verification](experiment-20-intermediate-representations.md) is [complete](experiments/20-intermediate-representations/report.md). It varied access to programs, property statements and checked proofs for three fixed Lean implementations.
2. [21 — Direct verification versus verified derivation](experiment-21-verified-development.md) is [complete](experiments/21-verified-development/report.md). It measured proof construction, reuse, integration and cumulative costs across a family of verified queues.
3. [22 — The economics of verified optimisation search](experiment-22-verified-optimisation-search.md) is [complete](experiments/22-verified-optimisation-search/report.md). It measured verified performance against total development cost for four workflows on compaction and FIFO queues.
4. [23 — Property discovery and constraint-guided optimisation](experiment-23-property-discovery.md) is [complete](experiments/23-property-discovery/report.md). It tested how well a prior implementation, measurements, explanations and resource checks transfer to related computations.
5. [24 — Resource guarantees and typed machine-oriented representations](experiment-24-typed-low-level.md) is [complete](experiments/24-typed-low-level/report.md). It compared stated limits, diagnostics and enforcement, then tested the effect of spare input capacity on storage reuse.
6. [25 — Verification as infrastructure for dense optimisation exploration](experiment-25-verified-exploration.md) is [complete](experiments/25-verified-exploration/report.md). It compared proof scheduling, held-out transformation combinations and seven sequential delivery decisions.
7. [26 — Diversity, density and the compiler as an estimator](experiment-26-diversity-density.md) is [complete](experiments/26-diversity-density/report.md). It compared compiler screening, portfolio refinement and open search on lookup and aggregation.
8. [27 — Representation and optimisation](experiment-27-representation-optimisation.md) is [complete](experiments/27-representation-optimisation/report.md). It compared Rust, LLVM IR and assembly for discovery and refinement, with separate advice and live checking trials.
9. [28 — Decomposing the optimising compiler](experiment-28-compiler-decomposition.md) is [complete](experiments/28-compiler-decomposition/report.md). It measured how source decisions interact with LLVM optimisation, tested reduced pipeline transfer and compared agent inspection and control.
10. [29 — Portable correctness evidence across optimisation strategies](experiment-29-portable-verification.md) is [complete](experiments/29-portable-verification/report.md). It measured proof reuse, checked resource limits after compilation and tested whether portable evidence improved optimisation search.
11. [30 — The cost of establishing machine-code correspondence](experiment-30-machine-code-correspondence.md) is [complete](experiments/30-machine-code-correspondence/report.md). It compared instruction templates and data-flow checks, measured transfer to independent compaction loops and extended two cases through return.
12. [31 — Who should establish the meaning of machine state?](experiment-31-producer-evidence.md) is [complete](experiments/31-producer-evidence/report.md). It compared recovering loop invariants from machine code with supplying and checking them across changes in compilation.
13. [32 — Reusable semantics for checking vector implementations](experiment-32-vector-semantics.md) is [complete](experiments/32-vector-semantics/report.md). It compared direct arguments, symbolic interpreters and checked vector equations across adjacent differences and bitmap scans.
14. [33 — Predictable lowering, explicit abstractions and machine-code correspondence](experiment-33-predictable-lowering.md) is [complete](experiments/33-predictable-lowering/report.md). It compared ordinary Rust, explicit C macros and flat typed IR under matched compiler pipelines, with a separate Machine IR pilot.
15. [34 — The economics of applicability](experiment-34-applicability.md) is [complete](experiments/34-applicability/report.md). It compared finding applications, establishing caller facts and checking explicit evidence through independent construction, transfer and edits.
16. [35 — Evolving verified low-level implementations](experiment-35-verified-low-level-evolution.md) is [complete at bounded scope](experiments/35-verified-low-level-evolution/report.md). It compared Rust MIR and linked proofs, tested the value of retaining Lean abstractions and followed a two-word library through independent edits.
17. [36 — The economics of portability](experiment-36-portability.md) has [results](experiments/36-portability/report.md) for Rust, LLVM IR, CLIF and assembly, including worker verification, matched maintenance and [native AMD64 and Arm64 measurements](experiments/36-portability/native/README.md).

Experiments 32 and 33 used [separate reserved implementations](experiments/32-vector-semantics/reserve.md). The [correspondence comparison](experiments/33-predictable-lowering/proof/report.md) records which checked rules transferred and what required additional work.

## Experimental record

The [experiments directory](experiments/) contains reports, code, scripts and evidence. The original research established the following starting points; the reports contain the qualifications and reproducibility details.

| Experiment | Subject |
| --- | --- |
| [01](experiments/01-source-to-c/report.md) | Lean source-to-C transformations and compilation |
| [02](experiments/02-property-driven-updates/report.md) | Property-driven updates and ownership |
| [03](experiments/03-static-selection/report.md) | Proved implementation selection |
| [04](experiments/04-efficient-primitives/report.md) | Primitives, representations and alignment |
| [05](experiments/05-activity-grid/report.md) | Maintaining an activity grid |
| [06](experiments/06-rust-grid/report.md) | Matched Rust and Lean implementations |
| [07](experiments/07-rust-selection/report.md) | Borrowing, snapshot reuse and selection |
| [08](experiments/08-rust-correspondence/report.md) | Lean models and Rust correspondence |
| [09](experiments/09-rust-evolution/report.md) | Compilation and producer evolution |
| [10](experiments/10-rust-compiler-optimisations/report.md) | Reconstructing compiler optimisations in Rust |
| [11](experiments/11-ocaml-oxcaml/report.md) | OCaml/OxCaml representations and checked interfaces |
| [12](experiments/12-profile-guided-improvement/application-report.md) | Profile-guided improvement in [the grid](experiments/12-profile-guided-improvement/grid-report.md) and ripgrep |
| [13](experiments/13-long-running-service/report.md) | Runtime regimes and latency/throughput trade-offs in Pelikan |
| [14](experiments/14-software-evolution/report.md) | Maintaining improvements through upstream evolution |
| [15](experiments/15-conditional-evolution/report.md) | A caller stops establishing a precondition |
| [16](experiments/16-switching/report.md) | Alternative preparation, switching and performance revalidation |
| [17](experiments/17-compiler-effort/report.md) | Interaction between source optimisation and compiler effort |
| [18](experiments/18-retained-evidence/report.md) | Value and costs of retained evidence for agents |
| [19](experiments/19-silent-preconditions/report.md) | Agent maintenance under silent changes to guarantees |
| [20](experiments/20-intermediate-representations/report.md) | Intermediate programs, theorem statements and checked proof reuse in Lean |
| [21](experiments/21-verified-development/report.md) | Cumulative verification effort across queue representations and operation changes |
| [22](experiments/22-verified-optimisation-search/report.md) | Verified optimisation search, family construction and matched proof costs |
| [23](experiments/23-property-discovery/report.md) | Property discovery, search with retained evidence and limits of resource checks |
| [24](experiments/24-typed-low-level/report.md) | Resource bounds in Lean, caller capacity, native probes and enforcement |
| [25](experiments/25-verified-exploration/report.md) | Proof reuse, dense exploration and sequential delivery in Lean |
| [26](experiments/26-diversity-density/report.md) | Compiler screening, implementation diversity and search budgets in Rust |
| [27](experiments/27-representation-optimisation/report.md) | Discovery, local refinement and register checks in Rust, LLVM IR and assembly |
| [28](experiments/28-compiler-decomposition/report.md) | LLVM pass ablations, backend decomposition, pipeline transfer and agent control |
| [29](experiments/29-portable-verification/report.md) | Proof reuse, linked code checks and optimisation search across implementations |
| [30](experiments/30-machine-code-correspondence/report.md) | Machine-code correspondence, register roles and the cost of checking complete functions |
| [31](experiments/31-producer-evidence/report.md) | Producer equations, automatic register mapping and the cost of checking changed lowerings |
| [32](experiments/32-vector-semantics/report.md) | Checked vector equations, delayed counting and the cost of independent review |
| [33](experiments/33-predictable-lowering/report.md) | Predictable lowering, compiler effort, linked layout and correspondence across matched implementations |
| [34](experiments/34-applicability/report.md) | Establishing applicability through caller facts and checked evidence |
| [35](experiments/35-verified-low-level-evolution/report.md) | Retained proofs, linked arithmetic and maintenance in Rust and assembly |
| [36](experiments/36-portability/report.md) | Second-target costs, shared arithmetic proofs and independent optimisation transfer |

## What we are not assuming

We have not established that high-level source is always the best representation, that a simple reference always makes verification easier, that a stored recipe is preferable to transformed code, or that retaining more history improves agent performance.

Nor are we committed to replacing existing compilers, defining a universal optimisation language, formally verifying every existing application, or building an elaborate improvement infrastructure.

We want to determine these choices experimentally. The defining objective is to understand how representation, correctness, controllable implementation and accumulated optimisation knowledge can support effective software development by agents.
