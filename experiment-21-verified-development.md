# Experiment 21 — Direct verification versus verified derivation

[Experiment 20](experiment-20-intermediate-representations.md) holds the final implementation fixed and varies access to intermediate representations and proofs. This experiment compares the complete development workflows, including the cost of producing the implementation and its correctness evidence.

## Question

Is a simple, verified reference plus successive verified transformations a more effective way to develop and maintain an efficient program than implementing efficient code and verifying it directly? Does the answer change after a semantic revision?

Start in Lean so the actual executable source and its mathematical specification can be related mechanically. Do not claim that a Lean source proof verifies the compiled native binary. Full machine-oriented refinement is a later experiment.

## 21.1 — Select common tasks and objectives

Use the results of 20 to choose a few computations with meaningful optimisation opportunities and nontrivial correctness conditions. Use new instances or extensions, not the exact problems and final answers already supplied in 20. Prefer at least one algebraic transformation problem, one imperative state/representation problem and, if feasible, one with modular boundaries.

Examples:

- Filtering/compaction with a fused aggregate and stable ordering.
- Bit-packed sets with partial final words, invalid indices and finite-width arithmetic.
- Ring-buffer or sliding-window operations with state preservation and wraparound.

Freeze a common specification and complete contract, input domain, held-out correctness checks, training workloads and independent performance workloads. Establish a feasible efficient reference/control implementation and proof outside the agent packets. Make the performance objective meaningful but attainable on the calibrated host. Do not make a particular implementation strategy part of the contract unless required by the API.

Correctness and performance are separate gates. Compare delivered verified implementations and including those that compile and prove but miss the target; do not silently discard either category. If a property such as no allocation matters, state how it is checked and distinguish a runtime observation from a formal resource proof.

## 21.2 — Development workflows

Compare independent agents working from the same externally specified behaviour:

| Arm | Workflow |
| --- | --- |
| A | Direct implementation: aim for efficient code, establish the invariants and prove the final contract |
| B | Verified reference: construct a clear executable reference and prove it; implement an efficient alternative independently and prove equivalence or refinement |
| C | Verified derivation: construct and verify a reference, then derive progressively improved implementations, checking the relationship at each retained step |
| D | Unconstrained: choose any workflow and representations that satisfy the final gates |

Choose comparable compute/time budgets following independent calibration in 20 or fresh pilots. Supply the same standard Lean libraries, tools and performance data; do not give one group an existing specialised solution for free. A may use helper lemmas and intermediate abstractions, and D may naturally adopt any of the other strategies. Record intended assignment and actual workflow separately. Avoid forcing gratuitous steps on B or C: the minimum useful derivation is itself a result.

The starting mathematical specification is common. Building and verifying an executable reference, intermediate implementation, transformation library or auxiliary model counts towards the group's effort. If reusable infrastructure is provided, either offer it to all arms or measure preparation and amortisation explicitly in a separate comparison. Do not artificially forbid useful proof automation.

For C, record actual intermediate versions and per-step proof checks. It is not sufficient to develop a fast final implementation and afterwards label its full correctness proof a derivation. Equally, a derivation may use one large valid transformation if it works. Avoid requiring that every experimental edit be verified before any benchmark: distinguish speculative exploration from accepted checked steps.

Use several independent sessions per problem/condition with randomised blocks and a predeclared stopping rule. Scale after calibration rather than launching an enormous factorial study. No access to other sessions or hidden evaluation material. Use 20's acceptance and provenance conventions.

## 21.3 — Score initial development

Assess:

- Final source satisfies the external contract by checked proofs, subject to the common trust policy.
- Correctness of any claimed intermediate relationship.
- Native performance under identical documented compiler/target settings, with independent workloads; code size and allocation observations where relevant.
- Total effort to achieve a verified implementation and, separately, a verified implementation meeting the performance objective.
- Proof-development cost, source work, benchmarking, infrastructure generation, failed alternatives and the actual use of invariants.

Require the final theorem to refer to the actual delivered source definitions. The grader must prevent altered specifications, weakened preconditions and prohibited proof gaps or axioms. A reference-equivalence claim must compose with the checked reference contract. Record trusted libraries and the source/native-code boundary.

Compare quality at equal budgets as well as effort to a fixed quality threshold. Benchmark correctness and performance independently and retain raw observations; use paired rounds, independent data, host controls and placement checks where relevant, following the earlier experiments. Do not assume that a more abstract source with a smaller proof is faster.

## 21.4 — Change the specification

Freeze a meaningful semantic change before issuing it to the maintainers and keep it unavailable during initial development. It should affect the computation or representation invariants, not just rename a function. Examples:

- Only the first occurrence of each matching element survives.
- A fused aggregate gains a new overflow/saturation policy.
- A ring-buffer operation must return displaced data as well as the new state.
- Bit-packed operations accept a partial final group under a modified boundary contract.

Use a common revised contract. Prefer continuation in the same agent workspace for the primary comparison so each can use the evidence it created. If feasible, add a fresh-agent handoff on the retained workspace as a separate condition. Retain the same initial solutions, even suboptimal ones, rather than selecting winners retrospectively.

Let groups repair or discard previous implementations and proofs; charge that work. Verify each revised solution against the new external contract. Record which previous lemmas, derivations, proofs and implementation decisions remain valid, which can be adapted, and which must be regenerated. A proof that checks syntactically but no longer establishes the intended behaviour is not a success.

Compare cumulative effort and performance across both revisions, including regret from a previously attractive but now inappropriate optimisation. Account for unequal initial success rates instead of quietly analysing only the most successful workflows. If repair is impossible within budget, retain the failure.

## 21.5 — Interpretation and deliverables

We want to distinguish at least three hypotheses:

1. Obvious implementations expose useful invariants and simplify proof discovery.
2. Local refinement steps are cheaper to establish than a direct global equivalence.
3. Retained proof and transformation structure improves subsequent development.

Any of these might hold independently, or none might hold for current agents. Formal methods and problem class may interact with the outcome. For example, a solver-friendly direct equivalence may offer little opportunity for staged proofs, while imperative refinement may benefit more.

Publish the specifications, actual workflow records, implementations, proof sources, performance evidence, revised contracts and results under `experiments/21-verified-development/`. State scope and limitations. Report how much of the cost was one-time proof/library development versus recurrent application or repair. Do not turn a successful workflow into a general-purpose framework prematurely.

Use promising reusable transformations and the effort observations as inputs to [Experiment 22](experiment-22-verified-optimisation-search.md). The results will also help decide how much of the representation continuum to introduce in [Experiment 23](experiment-23-typed-low-level.md).
