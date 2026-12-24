# A development and improvement environment for software

## Motivation

Software optimisation is usually treated as an implicit part of compilation. Compilers repeatedly discover opportunities, apply transformations, and discard most of the reasoning and intermediate representations behind those decisions. Build caches can preserve the resulting binaries, but ordinarily do not preserve reusable, understandable source-level improvements.

An alternative is to treat optimisation as an ongoing development activity. Start with a clear implementation or specification, derive better implementations when justified, retain them as intelligible artefacts, and choose between them according to the requirements of a particular deployment. The compiler should increasingly be responsible for efficient lowering and code generation, rather than rediscovering high-level improvements on every build.

**Our hypothesis is that a substantial share of optimisation work can be done once, retained as understandable source and reused across builds and source changes.** If so, we should be able to reduce recurrent compilation costs while maintaining or improving runtime performance.

This is influenced by the functional program transformation tradition, including John Darlington's work on deriving efficient programs from simple, obviously correct specifications. Coding agents may reduce the cost of exploring and maintaining alternatives. We want to measure how much that changes which improvements are worth pursuing.

The aim is **not just faster compilation**. It is an environment in which engineering effort can accumulate across the lifetime of a changing software system, and can be directed towards the parts of the system that benefit most from improvement.

## Research aims

1. **Persistent source-level optimisation.** Investigate how much useful optimisation can be expressed in the original programming language, keeping the resulting implementations readable, editable, independently testable and, where appropriate, formally verifiable.
2. **Reduce recurrent compiler work.** Investigate whether optimised source can achieve comparable or better performance with cheaper compiler pipelines. Ideally, the remaining compilation task approaches efficient code generation, but the appropriate division of work is an empirical question.
3. **Compositional optimisation.** Use explicit semantic properties of functions, interfaces and representations to enable transformations without repeatedly inspecting their implementations or performing whole-program analysis.
4. **Multiple implementations and explicit selection.** Retain alternatives that are appropriate for different input distributions, resource constraints, hardware and operational objectives, rather than assuming there is a single best implementation.
5. **Selective application of effort.** How many builds or executions does it take to recover the cost of discovering, verifying and maintaining an alternative? How often do changes invalidate it before then?
6. **Incremental improvement.** Preserve useful derived code and evidence across changes to the original source. Detect invalidated assumptions, repair implementations where economical, and regenerate or retire others.
7. **Extensibility.** Make the tools for transformation, inspection, benchmarking, verification and selection available to both agents and developers. Allow new tools and techniques to emerge from experiments rather than designing all of them up front.
8. **Language independence.** Start with Lean, then extend to Rust. Compare OCaml and OxCaml to test which optimisation decisions can be enforced across module boundaries. The long-term environment should not depend on a single compiler or source language, although Lean may serve as a common language for specifications, properties and proofs.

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

### Example — fusing a collection pipeline

Suppose we want to sum the squares of the even numbers in a list. The reference spells out the three operations. The derived version performs them in one traversal.

```lean
def sumEvenSquares (xs : List Nat) : Nat :=
  ((xs.filter (fun x => x % 2 == 0)).map (fun x => x * x)).foldl (· + ·) 0

def sumEvenSquaresFused (xs : List Nat) : Nat :=
  xs.foldl (fun acc x => if x % 2 == 0 then acc + x * x else acc) 0

theorem sumEvenSquares_eq (xs : List Nat) : sumEvenSquaresFused xs = sumEvenSquares xs := by
  simp [sumEvenSquaresFused, sumEvenSquares, List.foldl_map, List.foldl_filter]
```

The proof uses two standard library identities to bring the map and filter into the fold. Both versions add the same squares in the same order. Whether fusion saves allocations depends on how Lean compiles the reference and whether it can reuse the input storage.

For a deployment with a fixed latency target, first establish which implementations meet the correctness requirements. If both meet the latency target on the deployment workload and the fused version is cheaper to build, select it at build time. If Lean already generates equivalent code, keep the simpler reference alone.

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

### OCaml and OxCaml

[Experiment 11](experiments/11-ocaml-oxcaml/report.md) ran the same grid on upstream OCaml and OxCaml. Ordinary OCaml could pack cells, traverse packets directly and reuse private storage. OxCaml could also specify an unboxed result at an opaque boundary and reject clients that retained local packet views or reused consumed handles. In 27 reserved workloads the edited services using portable and extended source on the same OxCaml compiler stayed within 5% of each other. The compiler settings mattered more for speed here. A unique handle still needed a private constructor to control aliases to its storage.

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

Distinguish one-time costs (discovering a transformation, finding or constructing a proof, exploring alternatives) from recurrent costs (validating a changed implementation, compiling, linking, selecting and executing it). When estimating compilation savings, count only builds that actually recompile the affected code.

For example, an improvement that costs 600 CPU-seconds to generate and validate and saves two CPU-seconds per recompilation breaks even after 300 recompilations, assuming unchanged execution costs and no maintenance. Track how many recompilations occur before revalidation or repair is needed and include that work in the next estimate. Report developer effort, compute usage and elapsed time separately unless there is an explicit basis for comparing them.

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

Compare original and transformed source with fixed compiler settings, then vary the settings to measure dependence on the conventional optimiser. Use the ordinary release build to set a runtime target. For each implementation, find the cheapest measured compilation pipeline that meets that target. This separates savings available through compiler flags alone from those that require a source change.

## Initial research sequence

1. **[Lean source-to-C characterisation](experiment-01-lean-source-to-c.md).** The [first results](experiments/01-source-to-c/report.md) show large runtime improvements on some kernels. Reusing a compiled interpreter removed most of the apparent incremental build saving from specialisation. [Reproduce the measurements](experiments/01-source-to-c/method.md).
2. **[Property-driven transformations](experiment-02-property-driven-updates.md).** [The results](experiments/02-property-driven-updates/report.md) show how moving a caller’s last read removed an array copy. The [implementation contract](experiments/02-property-driven-updates/current_value_update.yaml) separates the schedule proof from the ownership conditions that affect cost.
3. **[Property-driven static selection](experiment-03-static-selection.md).** The [proved wrapper](experiments/03-static-selection/report.md) compiled identically to a direct call. Removing the index list saved 23% on a dense snapshot pipeline. No fixed current-value choice cleared the 5% threshold across the mixed workload.
4. **[Efficient primitives, storage and alignment](experiment-04-efficient-primitives.md).** The [measurements](experiments/04-efficient-primitives/report.md) show when fixed-width Lean expressions lower well and how the cost of packing or padding changes the preferred implementation. Direct packed production with native word access saved 30–37% in two update pipelines.
5. **[Maintaining an activity grid](experiment-05-activity-grid.md).** The [held-out evaluation](experiments/05-activity-grid/report.md#held-out-evaluation) favoured tight packed storage with current updates for scheduled scans and snapshot updates for external reports. The choices survived overlapping queries and audit retention.
6. **[Rust experiment series](darlington-rust-experiment-series.md).** The [matched activity-grid study](experiments/06-rust-grid/report.md) found that an owned vector was competitive across all eight fresh workload mixes. External report decoding and audit retention left more room for improvement than the isolated Rust reduction.
7. **[Static choices in Rust](experiments/07-rust-selection/report.md).** Borrowing packet data cut mean time by 40% on 27 fresh workloads. Reusing snapshot storage brought the saving to 55% for eight-stream batches on this allocator. The fixed implementation matched the static choices. Reuse slowed audited scheduled scans.
8. **[Lean specifications and Rust correspondence](experiments/08-rust-correspondence/report.md).** Lean proved ordered decoder equivalence and atomic first-occurrence updates for the models. Three Rust implementations agreed with the specified observations on 7,500 batches. Swapping fragments in a faulty build changed decoded order in 4,307 batches while leaving every grid unchanged.
9. **[Rust compilation and application evolution](experiments/09-rust-evolution/report.md).** Recycling receive buffers preserved the Lean proofs and executable oracle. Partial borrowing with explicit O3 gave the cheapest qualifying build. Ordinary release with partial borrowing ran fastest on the reserved workload. Code placement and delivery size changed individual rankings.
10. **[Reconstructing compiler optimisations in Rust](experiments/10-rust-compiler-optimisations/report.md).** Separate fragment loops, equal-length slices and a stride-one scan reduced mean stream time across four placements on the [reserved mix](experiments/10-rust-compiler-optimisations/report.md#reserved-evaluation). Paired savings were 9–18% at explicit O3 and 2–9% in ordinary release. Individual cases lost up to 27%.
11. **[Optimisation in OCaml and OxCaml](experiment-11-ocaml-oxcaml.md).** The [results](experiments/11-ocaml-oxcaml/report.md) separate the effects of compiler settings, source representations and enforceable interfaces under changes of caller.
12. **[Profile-guided improvement and code layout](experiment-12-profile-guided-improvement.md).** On the [grid](experiments/12-profile-guided-improvement/grid-report.md), code placement could reverse the effect of PGO. On [ripgrep](experiments/12-profile-guided-improvement/application-report.md), avoiding unnecessary path resolution and matcher construction saved 19.7% of elapsed time on the first reserved mix. PGO brought the combined saving to 22.6%.
13. **[Profile-directed improvement in a long-running service](experiment-13-long-running-service.md).** In [Pelikan Segcache](experiments/13-long-running-service/report.md), keeping larger buffers saved allocations with no clear latency benefit. Longer trials exposed a persistent delay that TCP_NODELAY avoided at the cost of CPU and throughput headroom.
14. **[Replay real software evolution](experiment-14-software-evolution.md).** Across [50 upstream changes to ripgrep](experiments/14-software-evolution/report.md), two edits saved about 4.5% on the reserved searches. Direct integration and retained alternatives shipped identical binaries. Fewer reviews did not repay the extra setup for retaining alternatives.
15. **[When a caller stops establishing a precondition](experiment-15-conditional-evolution.md).** In a [second ripgrep replay](experiments/15-conditional-evolution/report.md), a cleanly merged optimisation returned an excluded file despite passing the upstream tests. Both maintainers caught the change, made the same repair and saved about 3.3% across the reserved searches. Recording an observed missing path prevented the error.
16. **[Repeated implementation switches](experiment-16-switching.md).** Across [nine switches in ripgrep](experiments/16-switching/report.md), preparing both versions early reduced the longest modelled switch from 3.7 s to 19 ms. A Git commit worked as well as a retained patch. Switching with an existing flag saved 6.2% on one set of files and cost 1.5% on a byte-identical second set.
17. **[Can source optimisation replace compiler work?](experiment-17-compiler-effort.md)** In [three Rust applications](experiments/17-compiler-effort/report.md), eight of twelve initial comparisons showed little interaction. Borrowing let the grid meet its average runtime target at O2. Original ripgrep and the Unicode generator already qualified at O1 and O2 respectively. Requiring every workload to pass changed two decisions.
18. **[What is retained evidence worth?](experiment-18-retained-evidence.md)** In [32 independent maintenance sessions](experiments/18-retained-evidence/report.md), all four evidence conditions passed every hidden test. Extra evidence gave no consistent time saving. One maintainer quickly reused an old performance decision while another found a faster implementation.
19. **[When a caller quietly stops supplying a guarantee](experiment-19-silent-preconditions.md).** All [20 ripgrep maintainers](experiments/19-silent-preconditions/report.md) compared against the same release reference and kept the shortcut where safe. The summary and proof gave no clear additional benefit. None of the four offered retrieval requested either record.

Use performance models to propose source changes and choose between eligible implementations. Judge those choices by measured costs across the complete pipeline. Let repeated findings determine which tooling to build.

## Non-goals for the initial experiments

- Designing a new general-purpose language, compiler, transformation DSL or optimisation database.
- Requiring formal proofs of every implementation before collecting useful data.
- Searching exhaustively for instruction-level superoptimisations.
- Replacing existing build systems or implementing a production runtime optimiser.
- Optimising an entire application indiscriminately.

The defining objective is an inspectable development and improvement environment in which optimisation effort becomes accumulated engineering work, not merely computation repeated by a compiler.
