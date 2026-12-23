# A development and improvement environment for software

## Motivation

Software optimisation is usually treated as an implicit part of compilation. Compilers repeatedly discover opportunities, apply transformations, and discard most of the reasoning and intermediate representations behind those decisions. Build caches can preserve the resulting binaries, but ordinarily do not preserve reusable, understandable source-level improvements.

An alternative is to treat optimisation as an ongoing development activity. Start with a clear implementation or specification, derive better implementations when justified, retain them as intelligible artefacts, and choose between them according to the requirements of a particular deployment. The compiler should increasingly be responsible for efficient lowering and code generation, rather than rediscovering high-level improvements on every build.

This is influenced by the functional program transformation tradition, including John Darlington's work on deriving efficient programs from simple, obviously correct specifications. It also takes advantage of the considerably lower cost of exploring and maintaining alternative implementations with coding agents.

The aim is **not just faster compilation**. It is an environment in which engineering effort can accumulate across the lifetime of a changing software system, and can be directed towards the parts of the system that benefit most from improvement.

## Research aims

1. **Persistent source-level optimisation.** Investigate how much useful optimisation can be expressed in the original programming language, keeping the resulting implementations readable, editable, independently testable and, where appropriate, formally verifiable.
2. **Reduce recurrent compiler work.** Investigate whether optimised source can achieve comparable or better performance with cheaper compiler pipelines. Ideally, the remaining compilation task approaches efficient code generation, but the appropriate division of work is an empirical question.
3. **Compositional optimisation.** Use explicit semantic properties of functions, interfaces and representations to enable transformations without repeatedly inspecting their implementations or performing whole-program analysis.
4. **Multiple implementations and explicit selection.** Retain alternatives that are appropriate for different input distributions, resource constraints, hardware and operational objectives, rather than assuming there is a single best implementation.
5. **Selective application of effort.** Use measurements, runtime observations and deployment needs to determine where additional optimisation and verification are worthwhile.
6. **Incremental improvement.** Preserve useful derived code and evidence across changes to the original source. Detect invalidated assumptions, repair implementations where economical, and regenerate or retire others.
7. **Extensibility.** Make the tools for transformation, inspection, benchmarking, verification and selection available to both agents and developers. Allow new tools and techniques to emerge from experiments rather than designing all of them up front.
8. **Language independence.** Start with Lean, then extend to Rust. The long-term environment should not depend on a single compiler or source language, although Lean may serve as a common language for specifications, properties and proofs.

## The programming model

### Reference implementations and derived implementations

A reference implementation may be deliberately simple or inefficient if that makes its semantics clear and its properties easy to establish. Derived implementations can include:

- Inlined, specialised or partially evaluated functions.
- Fused pipelines, accumulator-based loops and allocation-reducing transformations.
- Different algorithms, representations, layouts and data structures.
- Explicit memory management or carefully selected low-level primitives.
- Implementations specialised for a particular CPU, instruction set or input regime.
- Eventually, independently maintained IR, C, Rust or assembly implementations.

Not all improvements warrant a separate reference version. When a transformation makes the original implementation better without compromising clarity, change the original. Keep alternatives when they serve distinct purposes, preserve a useful specification, have different performance characteristics, or depend on a different set of assumptions.

An optimisation need not begin life as a general rewrite rule. A one-off source edit can be useful. If a class of improvements recurs, extract a transformation script, a parameterised procedure, a verified transformation or a language mechanism as appropriate. Avoid forcing every improvement to use a predefined taxonomy.

### Semantics and properties

Properties form part of the useful interface of a component, not just its internal documentation. For example, algebraic identities, associativity, input ranges, representation invariants and independence properties can enable optimisations without inlining the component.

Lean offers a particularly good environment in which to explore this: a reference implementation and a derived implementation can coexist with a theorem relating them. Proofs of conditional equivalence can identify the precise domain on which a specialisation is valid.

Verification should be gradual. Differential tests, property tests and benchmarks can be useful early evidence; proofs give stronger guarantees when feasible and valuable. Record the distinction. A functional equivalence theorem is not automatically a proof of allocation behaviour, timing, memory safety of external code, or correctness of the native compiler. Stronger guarantees require appropriate resource semantics, refinement arguments or verification of the relevant lower-level implementation.

Resource properties such as unique use, non-aliasing, bounded allocation and stack usage are promising research areas. It is not assumed that proving these properties in ordinary Lean automatically changes the generated code. Part of the research is discovering which mechanisms can connect such properties to implementation and compilation decisions.

### Implementation selection

Implementation selection should be explicit and have a known cost. Different decisions can be made at different times:

| Stage | Information available |
| --- | --- |
| Improvement | Semantic properties, experiments, accumulated workload evidence |
| Build | Target hardware, deployment configuration, required capabilities |
| Initialisation | Actual hardware, configuration and available resources |
| Request | Input size, shape, characteristics and resource limits |
| Execution | Changing workload and runtime observations |

Prefer resolving a decision earlier when the information is already known and doing so does not compromise adaptability. For a known homogeneous deployment, build only the relevant CPU implementation; for heterogeneous or input-dependent workloads, select appropriately at runtime.

Correctness conditions are constraints on selection, not performance preferences. An implementation is eligible only where its required assumptions are met, subject to the project's chosen assurance policy. Among eligible implementations there may be trade-offs between latency, throughput, code size, memory use, compilation cost and other objectives. Preserve evidence rather than collapsing these into a universal ranking.

## The compilation model

We want to reuse standard compilers initially. The main research emphasis is on expressing improvements and implementation choices at source level, avoiding unnecessary reliance on hidden optimisation heuristics.

A conceptual pipeline is:

```text
Reference source, specifications and properties
                 |
      persistent improvement work
                 |
      derived implementations + evidence
                 |
      explicit implementation selection
                 |
      selected program + compiled artefacts
                 |
      conventional lowering/code generation
                 |
             executable
                 |
       observations and measurements
                 |
           improvement backlog
```

The unit of optimisation need not coincide with the unit of compilation. An improvement may affect a function, a pipeline, a representation and all its consumers, or several interacting components. The selected program can subsequently be partitioned into convenient compilation units.

Expensive interprocedural work such as some kinds of specialisation and inlining could happen during improvement rather than repeatedly during builds or link-time optimisation. Separately compiled implementation variants could be reused where dependency and ABI constraints permit. Ordinary build caching is complementary, but is not a substitute for retaining understandable transformations and their evidence.

We do not intend to reimplement register allocation, instruction selection, scheduling or linking at the outset. Nor do we insist that optimisation at source level can express every machine-level improvement. Lower-level replacements or alternative backends are options if experiments reveal significant limitations.

### Lean first

Lean provides executable functional source, explicit propositions and proofs, metaprogramming, existing transformation and replacement mechanisms, and an inspectable C compilation output.

The C output is a particularly useful boundary: it enables studying the transformations performed by Lean separately from the downstream C compiler. It exposes representation, reference counting, allocation, closure calls and control flow. We can compile the same generated C under different optimisation levels and compare alternative Lean implementations using identical C compiler flags.

Existing facilities such as compiler IR tracing, specialisation and inlining attributes, compiler simplification theorems (`csimp`), and external implementations are worth investigating. We should not modify the compiler before establishing what the standard pipeline already achieves.

### Rust second

Rust is a second source-language target, not a different research programme. It brings an existing ownership model, explicit low-level operations, a substantial ecosystem and realistic larger applications.

Initial integration can use source generation, normal Rust functions/traits and build-time selection, with Cargo's crate-level optimisation settings and rustc's function-level target-feature mechanisms where useful. More precise compilation partitioning or external native artefacts may be investigated later. The objective is explicit, cheap selection and translation, not to build a new Rust optimiser.

We may use Lean for specifications of Rust implementations and for proofs against suitable models of their semantics. We must not confuse a proof about a Lean model with a verified correspondence to Rust code: that correspondence is a separate obligation with language-specific trusted assumptions.

## The improvement loop

The environment should make it easy to:

1. Observe program behaviour in benchmarks and production.
2. Identify opportunities and formulate hypotheses.
3. Decide where additional effort is justified.
4. Generate or repair an alternative implementation.
5. Check correctness and evaluate it in realistic conditions.
6. Retain source, evidence, assumptions and provenance.
7. Select an implementation for a build or deployment.
8. Observe the results again and revisit the decision as necessary.

Performance priorities are not limited to the hottest code. Cold code may benefit from size optimisation, and compile time, memory consumption, startup time and worst-case behaviour can matter. An improvement in an isolated microbenchmark may not improve the larger application.

Distinguish one-time costs (discovering a transformation, finding or constructing a proof, exploring alternatives) from recurrent costs (validating a changed implementation, compiling, linking, selecting and executing it). More expensive investigation can be justified for code that is reused frequently or has substantial operational impact.

## Artefacts and change over time

Keep the normal source structure of the program. Start with a lightweight collection of readable, versioned artefacts:

- Reference source and specifications.
- Derived implementations and their applicable conditions.
- Proofs, tests, benchmark observations and explanations.
- Transformation scripts where useful.
- Relevant generated C, IR and assembly for inspection.
- Build/selection choices, including compiler version, flags and target.
- Dependencies on source definitions, properties, representations and runtime interfaces.
- A log of potential improvements, unsuccessful experiments and unresolved questions.

Git and simple files are enough for the first experiments. Large or regenerable machine artefacts need not all be committed; retain the information needed to reproduce them, and keep particularly useful examples. Prefer structured formats where they serve a concrete need (benchmark records, provenance, selection), not a rigid schema for every possible transformation.

As a program changes, distinguish correctness validity, applicability, empirical performance relevance and native artefact validity. A proof can remain valid while a performance observation becomes stale; a compiler upgrade can require regenerating native code without invalidating a source-level transformation. Invalidation should be as precise as the evidence allows, with uncertain cases conservatively marked for revalidation rather than silently reused.

## Evaluation

We will measure both delivered performance and the work required to obtain it:

- Runtime latency, throughput, memory, allocations, code size and relevant hardware counters.
- Lean elaboration/proof and code-generation costs, downstream compiler time and linking time.
- Clean and incremental build costs.
- Discovery, validation and maintenance costs of optimised implementations.
- Correctness evidence and coverage of assumptions.
- Ability to reuse an improvement across changes, workloads and targets.

Compare original and transformed source with fixed compiler settings, and then vary the settings to measure dependence on the conventional optimiser. Use existing compiler-optimised builds as strong baselines. In particular, look for implementations that match conventional release performance with a cheaper compilation pipeline, rather than treating unoptimised machine code as an end in itself.

## Initial research sequence

1. **Lean source-to-C characterisation.** Construct a small suite of source-level alternatives and inspect the generated C, Lean IR and native code. Establish runtime and compilation-cost baselines across C compiler optimisation levels.
2. **Property-driven transformations.** Explore deriving and verifying alternatives using modular semantic properties, including proofs of conditional applicability.
3. **Compilation and selection.** Compare mechanisms for cheaply choosing among existing implementations, rebuilding affected pieces, and excluding unneeded variants.
4. **Continuous improvement.** Introduce workload changes and source revisions; investigate how observations create improvement tasks and how derived implementations and evidence survive change.
5. **Rust extension.** Repeat the experiments using Rust implementations and appropriate cross-language specification/verification mechanisms.

These are directions, not a fixed implementation roadmap. Findings from the first experiment should be allowed to change the subsequent agenda.

## Non-goals for the initial experiments

- Designing a new general-purpose language, compiler, transformation DSL or optimisation database.
- Requiring formal proofs of every implementation before collecting useful data.
- Searching exhaustively for instruction-level superoptimisations.
- Replacing existing build systems or implementing a production runtime optimiser.
- Optimising an entire application indiscriminately.

The defining objective is an inspectable development and improvement environment in which optimisation effort becomes accumulated engineering work, not merely computation repeated by a compiler.
