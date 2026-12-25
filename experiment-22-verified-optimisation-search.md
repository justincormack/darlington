# Experiment 22 — Dense, verified exploration of optimisation alternatives

The previous experiments investigate whether intermediate representations and verified derivation help individual implementations. This experiment asks whether reusable transformations and richer performance knowledge are valuable when exploring many implementations.

## Question

Can verified or otherwise explicitly checked transformations reduce the marginal cost of exploring a substantial optimisation space? Does a denser record of that space help agents make better decisions under new workloads, targets or source changes, compared with retaining a few successful alternatives?

We do not aim to exhaust the space of arbitrary programs or build a general superoptimiser. Use bounded spaces that can be analysed, sampled and compared with limited agent-directed exploration.

## 22.1 — Define a useful bounded space

Choose a computation from 20–21 with reusable properties and meaningful runtime differences. A wrapping word reduction is a useful calibration case, but include a more substantial problem with interacting traversals or representations if feasible (e.g. filter/compact plus aggregate).

Define a small family of legal transformations and parameters. Example dimensions:

- Traversal/fusion versus separate passes.
- Number of independent accumulators and unroll factor.
- Scalar versus block/vector structure, and tail handling.
- Data layout, alignment or representation choice where relevant.
- Reuse of intermediate storage versus materialisation.
- Compiler configuration, kept a separate factor from source transformation.

A concrete transformation need not have every option. Choose dimensions from inspection or measurements, and freeze a bounded candidate generator and validity rules before evaluating search. Deduplicate semantically or structurally identical outcomes where possible; retain build identities and distinguish distinct source from identical emitted code. Do not count invalid candidates, redundant encodings or compiler-dependent behaviour as unexplained speedups.

Start with tens to a few hundred candidates, sized after a pilot. A complete factorial sweep of a small space is useful as an evaluator; a sampled design is acceptable where the space is more expensive. Reserve independent workloads and meaningful source/target changes.

The common contract should cover boundary cases, ordering, integer semantics and conditions needed for the transformations. Where possible keep proofs entirely within Lean for the actual executable source. If a separate Rust/native implementation is used, record the distinct correspondence and assurance obligations. Do not claim that a checked theorem about a generator's abstract output proves unrelated compiled code.

## 22.2 — Compare ways of establishing correctness

Select a manageable common subspace and compare:

1. Independently implement and verify individual variants.
2. Instantiate a reusable checked transformation or parameterised implementation with a proof covering the permitted conditions.
3. Compose a small set of checked steps to obtain variants, retaining the resulting proof or certificate where useful.

Record the actual setup cost of writing/verifying reusable transformations, their applicability conditions, proof/checking cost per candidate, effort to create candidates and false assumptions encountered. Use identical external contracts and equivalent verification requirements. The evaluator should not credit a generated candidate merely because it passed tests if the agreed gate requires a proof.

A single theorem covering a parameterised family is an acceptable and interesting solution; it need not be represented as a general rewrite engine. Some useful optimisations may require manual proofs or a different representation. Record the gap. Separate the cost of designing the transformation family from the cost of instantiating it. Explore speculative candidates if useful, but distinguish them from certified ones.

Measure the number of verified, genuinely distinct candidates reached per unit of effort. Compare performance of the best eligible candidates as the budget increases. A transformation library is valuable only if its fixed and recurrent costs can plausibly pay off; do not assume reuse before observing it. Use multiple agent attempts for any claims about agent productivity.

## 22.3 — Measure the performance landscape

On the frozen space, generate and benchmark the candidates under common declared backend settings and representative inputs. Use the existing measurement conventions: independent data, repeated shuffled paired rounds, actual binary identity, host/sibling controls, and placement diagnostics when necessary. Separate structural observations (traversals, requests, allocations, instruction mix) from measured runtime.

Record:

- Main effects and important interactions between transformation choices.
- Conditions for which a change is beneficial or irrelevant.
- Near-equivalent regions and rankings sensitive to workload or placement.
- Relevant code size, memory use and other costs alongside speed.
- Invalid, redundant, unsuccessful or inconclusive alternatives.

The best observed variant in this bounded space is a comparison point, not a global optimum. Do not promote an unexplained tiny speedup or noise-sensitive winner to a general rule.

Use this richer record as a controlled source of knowledge about the problem. Keep the full evaluator landscape hidden from the no-history and sparse-history search conditions. Measure on a separate reserve so agents cannot simply reproduce the benchmark labels used for selection.

## 22.4 — Search and knowledge reuse

Run budgeted searches under a common objective. First compare simple baselines:

- Fixed original/default and the best known previous implementation.
- Random or systematically sampled legal candidates.
- Agent-directed exploration with a limited number of benchmark evaluations.

If useful, add a small model-guided search or a search using compiler-derived candidates. Do not construct a new optimisation platform just to run this comparison.

Test, in a matched independent agent comparison, the value of prior knowledge:

| Condition | Evidence available |
| --- | --- |
| No history | Specification, generator or equivalent transformation interface, current task and measurement tools |
| Sparse history | A few previously useful implementations, conditions and measurements |
| Dense history | A structured summary or queryable table of the prior landscape, including interactions, near-ties and negative results |

All arms have the same candidate access and correctness requirements. Provide the same search/measurement budget, separately record actual inference and wall-time costs. Agents can discover implementations outside the bounded family if explicitly allowed for all arms; evaluate them separately and do not redefine the known optimum retrospectively.

Use an independent changed workload, target if feasible, or a meaningful revised computation with a common contract. The historical measurements must come from a distinct previous context; giving the dense arm the exact answers to the new task would test lookup rather than transfer. Also measure reuse where the decision should stay unchanged, as a control. Use several independent sessions and predeclared budgets (e.g. report best verified quality at 5, 20 and 50 evaluations if feasible).

Ask whether denser evidence helps find a good choice sooner, avoids repeated low-value experiments, or anchors the agent on an obsolete region. Charge collection, storage, retrieval, reading and revalidation costs, including setup. Compare presenting all measurements versus a concise summary/query interface only if data volume warrants it; no general retrieval infrastructure is needed.

## 22.5 — Deliverables

Under `experiments/22-verified-optimisation-search/` retain the candidate generator, correctness conditions/proofs, frozen space and workloads, raw measurements, identities, summaries, search traces and agent outputs. Include plots or tables of quality versus budget, setup/marginal proof costs, and interactions/uncertainty. Report negative findings faithfully.

The architectural question is whether reusable correctness-preserving transformations and dense optimisation knowledge change the economics of exploring alternatives. A useful answer may be that the generator is valuable for search but the final artefact should remain ordinary source, or that sparse knowledge is sufficient for a particular problem. Do not assume that transformation recipes must become the primary development representation.

The selected computations and transformation decisions can serve as material for [Experiment 23](experiment-23-typed-low-level.md), including tests of how much control is expressible in a lower-level representation.
