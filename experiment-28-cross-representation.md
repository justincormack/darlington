# Deferred proposal — Cross-representation optimisation and portable correctness arguments

**Deferred, not the current Experiment 28.** The active plan is now [Experiment 28 — Decomposing the optimising compiler](experiment-28-compiler-decomposition.md). Preserve this earlier proposal for reconsideration after those results. The original numbering and prospective deliverable paths below are historical; assign a new number before dispatching this work.

**Can an agent-directed environment choose the appropriate representation for each optimisation activity and reuse correctness evidence across changes of strategy, rather than forcing all implementations into a single representation or executable family?**

This experiment follows [Experiment 26](experiment-26-diversity-density.md) (exploration versus refinement and compiler-based estimation) and [Experiment 27](experiment-27-representation-optimisation.md) (representation effects and checked low-level properties). Run those first. Use their results to set the tasks, mechanisms and budgets, not to assume that switching is advantageous. In particular, a lower-level form should remain worth testing even if ordinary source can express the same behaviour.

[Experiment 25](experiments/25-verified-exploration/report.md) demonstrated low marginal proof cost within a fixed family, but little value from populating that family in advance. Unrestricted agents found better structural variants. The aim here is to let an agent change strategy and retain useful correctness arguments, without requiring the executable to preserve a particular proof-friendly abstraction.

## 28.1 — Questions and hypotheses

1. Can choosing the representation appropriate to an activity improve quality or reduce effort over working in one representation?
2. Do ordinary compilers provide a cheap intermediate evaluation that makes switching decisions more productive?
3. Can correctness evidence be reused when moving between strategies and representations, including when the concrete source no longer resembles the original?
4. Is a more explicit transformed executable easier to specialise and maintain than a parameterised family that relies on compiler optimisation?
5. Is any measured advantage sufficient to pay for conversion, proof preparation, revalidation and additional artefacts?

A representation-switching workflow may be no better than an unrestricted source agent that already inspects generated assembly. Define and measure actual changes of the editable/executable representation, separately from inspection or analysis in another representation.

## 28.2 — Choose a bounded cross-representation case

Select a computation with a substantive discovered structural alternative from Experiment 26 and a useful representation contrast from Experiment 27. Preserve the earlier contracts and caller assumptions where practical. Include one held-out workload or task with a changed requirement. Prefer one substantial case plus a small transfer to another strategy or module; do not construct an entire new compilation environment for the study.

Initial artefacts:
- an independent high-level specification with checked functional properties where practical;
- competitive ordinary source, and the corresponding emitted C/IR/native code;
- an editable machine-oriented form or checked assembly subset from Experiment 27;
- a small number of verified or justified transformation mechanisms and explicit correspondence boundaries;
- common benchmark, native correctness oracle, and resource tests.

Candidates might include a structurally distinct traversal, fresh/in-place storage choices, layout or block changes, explicit specialisation of a generic loop, and a lower-level refinement such as eliminating residual runtime dispatch or using an ISA primitive. Freeze the chosen proof/representation scope after a pilot. Include a task where no extra representation should be needed, to measure the cost of unnecessary switching.

Do not claim a theorem about machine instructions from a Lean source theorem alone. If only part of the lowering is modelled, prove that part and state the remaining trust assumptions. Prefer a modest sound checked correspondence for a restricted computation over extensive unchecked translations. Use existing language/toolchain support and generate ordinary source or assemblable code.

## 28.3 — Decouple proof abstractions from executable abstractions

Build the smallest mechanism that permits a correctness argument to survive a concrete implementation change. The goal is not to require every variant to be an instance of a generic executable function.

Separate:
- **Specification properties:** e.g. associativity, ordered output, modular arithmetic.
- **Strategy invariants:** e.g. relationship of processed prefix to pending work, or a storage representation invariant.
- **Local equivalences/refinements:** e.g. an explicit unrolled step implements repeated stepping, a literal skip loop refines a generic one under fixed arguments, two layouts represent the same abstract contents.
- **Resource and caller premises:** e.g. extents, alignment, uniqueness, permitted copies, capacity, target capabilities.
- **Implementation correspondence:** the relationship between the actual executable definitions or emitted machine operations and the model against which the claim is checked.

For example, prove a block composition or loop invariant once, then prove a small local correspondence for an independently written loop instead of forcing the loop through a generic policy parameter. Prove that two represented states implement the same abstract operation, then reuse the abstract operation's theorem. Use Lean equality/refinement or a checked certificate as appropriate. Where the premise depends on the caller, discharge it at the call site or test at the boundary with valid fallback. Record whether the premise is static, dynamic, sampled, or trusted.

Construct a matched set of meaningful transformations changing algorithmic structure, representation and local lowering. At least one should move beyond parameter changes. Compare equivalent versions under the same compiler flags and target:

| Route | Mechanism |
| --- | --- |
| I · independent | Write the optimised implementation and establish the required correctness directly from the common specification and ordinary lemmas. |
| P · parameterised family | Use a reusable proof tied to an executable family, with compiler specialisation. |
| E · explicit transformation | Produce specialised source or low-level code and compose existing correctness evidence through checked equivalence/refinement. |

Where P cannot represent a legitimate alternative, count that as a coverage limitation rather than fabricating a poor version. Where independent agents derive their own general proofs, retain and charge their work. In the matched comparison freeze the intended executable definitions or local changes before comparing proof routes; if proof repair changes the definition, recompile, remeasure and reclassify it. Also compare generated C/IR/assembly for residual branches, allocations, memory traffic and dispatch. Hold the executable fixed when measuring pure proof economics where possible; avoid attributing different code quality simply to proof checking.

Use a clean external proof/certificate checker, dependencies and axiom checks, and negative controls (proof of wrong worker, invalid rewrite, missing premise, incorrect lowering or incorrect instruction model). Track exact executable identities. Independently check native output and caller invariants; these are falsification and correspondence evidence, not theorems. Record trust/unknowns for any unchecked boundary.

Measure total proof construction and marginal proof work, obligations that survive a change unchanged, obligations needing adaptation, authoring and checker costs, failure and repair rates, time to obtain a usable implementation and generated executable quality. Batch equally where possible. Include a novel transformation or change to the contract that was not used to design the proof library. Record separate one-off setup, reusable mechanisms and investigator adaptation work; do not give E a free family proof or free code generator.

## 28.4 — End-to-end optimisation policies

All arms receive the same specification, competitive high-level starter, runtime evidence, common workload objectives and ordinary compiler access. If supplying prebuilt alternative representations or proof libraries, equalise the common information accessible to each arm and report marginal results and cold-start costs. Agent sessions should be independent. Start from the same algorithmic capability and caller obligations.

| Workflow | Editable representation and allocation |
| --- | --- |
| H · high-level only | Modify ordinary source, freely discover or refine strategies. Inspect generated code and use compiler hints/configurations. No persistent replacement in a lower-level representation. |
| L · low-level only | Start from a matched machine-oriented implementation. Explore and refine there, with the same independent specification and correctness/benchmark tools. Include setup and any restrictions. |
| F · fixed stages | Discover strategies at high level, estimate with cheap compiler settings, then refine selected winners at low level according to a frozen schedule. |
| A · adaptive switching | Choose when to discover, refine, validate or switch representations, including moving back up when low-level evidence suggests a new strategy. |
| V · adaptive with portable proofs | Same freedom and tools as A, plus the checked correspondence/rewrite library from 28.3; charge its creation and use. |

H can be an unrestricted source agent, including building automation and inspecting assembly. L must not receive a more optimised initial strategy silently. A and V should have the same feasible implementation choices and information; change the availability of reusable checked arguments, not the permitted semantics. Ideally both can adopt useful proof abstractions themselves. If the checker is integral to the only low-level representation, compare with and without the additional reusable equivalence library, not with enforcement removed silently. Record what is actually isolated. If resources are limited prioritise H, F, A and V, using L results from Experiment 27 only as context unless collected with equal tasks and budgets.

Choose budgets and repeat counts after calibration, covering initial delivery and later improvement; aim for at least three independent agent blocks per primary contrast. Freeze tasks, objectives, representations, allowed primitives, checker scope, starting artefacts, search/tool access, deadlines and nomination rules. Use a short and a longer allowance that realistically includes conversion and proof overhead. Charge generator/translator, preparation, agent inference, builds, linking, timing, checker and debugging work; show cold and warm accounts separately. Common evaluator work is distinct and provides no hidden feedback. Avoid counting waiting for requests as proof effort; separately record time spent actively on each activity where observable.

Track every representation transition, direction, reason, input/output identities and evidence reused/invalidated. A translation that merely produces inspectable assembly is not a switch unless subsequent work modifies/delivers it. A lower-level implementation called from ordinary source is valid if the module boundary, runtime cost and correspondence are included. Include the ability to abandon a failed translation and retain the last eligible result.

Primary outcome: best eligible **verified to the common stated standard** performance at fixed total expenditure, with separate outcome for any stronger machine/resource assurance. If end-to-end machine proof cannot be achieved uniformly, define the minimum common functional/test standard and report theorem strengths separately; do not silently give tested lower-level code the same status as a proved correspondence. Also report tested-but-unverified performance and proof misses. Evaluate frozen nominations on hidden workload seeds, measurement regimes and changed caller conditions. Charge conversion/dispatch, preprocessing and runtime fallback. Use paired/shuffled warm measurements, independent retiming and practical equivalence margins.

Compare:
- quality versus budget, time to first and best delivery;
- diversity of useful strategies and marginal value of local refinement;
- frequency and value of actual switches, including unnecessary ones;
- how often the compiler-based estimate redirects exploration successfully;
- proof work saved by carrying evidence across a structural or representation change;
- generated code quality, retained artefact size and additional build/maintenance costs;
- how often a low-level refinement motivates an algorithm/source-level improvement;
- where a switch introduces correspondence risks or loses useful semantic information.

For a controlled subcase compare allowing vs disallowing a particular transition on the same starting candidate, with comparable active budget. A fixed-stage policy provides a strong alternative to free-form agent control; an adaptive policy is only useful if its choices actually pay for themselves. If A and V converge to the same few implementations, the value of portable proofs may be confined to assurance or maintenance rather than performance.

## 28.5 — Change and maintenance

After freezing the main results, issue a held-out semantic/interface/workload change that affects a useful optimisation premise or performance objective. For example a caller ceases guaranteeing alignment or exclusivity, a count limit changes, or the workload shifts to a different operating regime. Choose a change that preserves some evidence and invalidates some evidence. Use the same substantive change and starting chosen implementation/evidence across the matched maintenance comparison where possible; keep each workflow's original portfolio for a separate naturalistic comparison.

Test whether agents can recognise obsolete premises, reuse invariant/equivalence proofs, repair the derived implementation, discard it or return to the high-level form and regenerate. Measure proof invalidation/reuse, elapsed active cost, delivery quality, regression detection and necessary artefact changes. Compare against ordinary source plus tests and direct proof; do not assume keeping all representations is beneficial. Keep a small portfolio and concise provenance unless a richer history has demonstrated value.

## 28.6 — Deliverables and conclusion

Retain under `experiments/28-cross-representation/` the frozen protocol informed by 26/27, source and model representations, proof/translation mechanism and exact trust boundaries, certificates and negative controls, task packets and traces, candidate and transformation ancestry, resource accounts, worker manifests, raw measurements, maintenance changes, reproduction steps and report.

Conclude separately about the value of switching, the value of portable correctness evidence, and the economics of explicit versus parameterised generation. A compelling result is a better eligible implementation at equal total cost, or equivalent quality/stronger assurance at less effort, including construction and later rework. Explain any conditional advantage that exists only with inherited infrastructure. If one representation dominates, or ordinary agents obtain all the benefits by inspecting generated code, publish that rather than recommending a complex multilevel environment. If experiment 26 or 27 finds little usable structure, simplify this pilot to the smallest remaining untested contrast and document the decision.
