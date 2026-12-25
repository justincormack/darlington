# Experiment 24 — Typed machine-oriented representations for agents

The original Darlington experiments established that much useful optimisation is expressible in ordinary source. They did not establish whether that source is the best working representation for agents. This experiment investigates the lower end of the abstraction continuum while preserving meaningful correctness constraints.

## Entry decision from Experiment 23

Review the results of [Experiment 23](experiment-23-property-discovery.md) before choosing a representation. Select at most two properties with demonstrated consequences across computations and an observed difficulty in expressing, checking or preserving them. Carry forward the strongest ordinary source, the cheapest working checker, a known failure and a valid alternative that a restrictive checker might exclude. Compare the cost of enforcing each property in the proposed representation with that existing solution.

If ordinary source and external checks suffice, record that result and reconsider whether to build the typed fixture. A performance correlation alone is insufficient reason to introduce a type. Keep the comparisons below conditional on this review.

## Question

Can a machine-oriented representation retain the type, modularity and verification advantages of higher-level source while exposing the control normally associated with IR or assembly? Are agents more effective with such a representation than with conventional optimised source or unstructured assembly?

Distinguish the informational value of symbolic structure and explanatory annotations from the value of enforcing properties mechanically. Do not assume assembly is intrinsically difficult for agents. Do not design a complete new language before testing a restricted example.

Relevant precedents include typed assembly languages and [Jasmin](https://jasmin-lang.readthedocs.io/en/stable/), which combines high- and low-level constructs and a verified compiler. Reuse suitable existing semantics, tools or libraries where practicable; any new language should be a small research fixture, not a production compiler.

## 24.1 — Choose equivalent representations

Reuse a computation from 20–22 with meaningful low-level implementation decisions. A packed integer reduction can calibrate the interface and code generation. Include a more demanding example such as stable compaction, bit-packed set operations or in-place traversal to expose memory, control-flow and representation invariants.

Establish one common external contract, data representation boundary, target ISA/ABI and independently checked behaviour. Prepare equivalent implementations at several levels:

- Idiomatic or explicitly optimised high-level executable source.
- Compiler-optimised IR or disassembly, retaining exact source/binary provenance.
- Human/agent-editable assembly with a defined ABI.
- The same low-level code with symbolic structure and explanatory properties.
- A typed machine-oriented representation with mechanically checked properties.

For the core comparison select three or four arms with clear distinctions rather than testing all combinations immediately. Keep the target computation and performance intent comparable. A high-level arm may compile to different machine code; that is part of the representation/generation question, not evidence that one representation is an equivalent input without checking.

Where possible provide a control in which annotated and typed variants have identical runtime instructions; the type checker, rather than different code quality, should be the planned distinction. If exact equality is not achievable, record differences and avoid attributing their effects to types alone.

## 24.2 — Minimal typed representation and lowering

Start by establishing feasibility with existing machinery. If useful, embed a restricted machine-oriented language in Lean with executable semantics, fixed-width scalar values, bounded arrays or memory regions, structured control flow, symbolic locals and explicit vector/instruction primitives. Index types or use checked contracts to express a few meaningful properties:

- Valid access extent, alignment and initialisation.
- Immutable/exclusive access or relevant aliasing conditions.
- Arithmetic ranges and overflow semantics.
- Module/function preconditions and results.
- Optional resource properties such as absence of allocation, if the semantics actually model them.

The semantics and type/property checks must be independently accessible. Include deliberately invalid examples that are rejected (e.g. out-of-bounds access, use of a consumed handle, invalid vector tail, violated alignment or contract). Show representative valid examples remain expressible. Start with the smallest set of guarantees relevant to the selected tasks.

Allow explicit implementation decisions: independent accumulators, vector operations, memory access patterns, loop structure, call boundaries and where practical instruction/register constraints. Compare these with a simple compiler/default route. For interesting constraints such as no spill loads/stores, distinguish a checked property of linked code from a semantic guarantee; do not treat a hint as a mandatory outcome.

Seek a reproducible path to actual executable code. This may use an existing backend, a small assembler emitter or a verified external mechanism. Inspect the timed binary and compare with ordinary optimised Rust/Lean or equivalent native code. A model interpreted in Lean can establish semantics and help evaluate development tasks, but alone does not establish machine-code quality.

If attempting verified machine-code correspondence, use a restricted target semantics and clearly state the verified theorem, ABI/memory assumptions, trusted assembler/linker/loader components and any remaining correspondence gaps. Never imply end-to-end verification from type checking an abstract IR or from testing generated assembly. A feasibility failure in the machine-code bridge is a legitimate result. Do not expand the experiment into verifying the full Lean compiler.

## 24.3 — Representation comparison

Use independent fresh agents with comparable task descriptions and external correctness requirements. Candidate tasks:

- Explain/extract a specified invariant, scored against concrete witnesses.
- Repair an injected boundary or semantic error.
- Implement a meaningful semantic change, such as a modified predicate, tail policy or result.
- Optimise for a new workload while preserving the contract.
- Retarget or integrate a component through a changed interface, where feasible.

Use independent calibration tasks to prevent the ceiling effects seen in 18–19. Freeze scored tasks and evaluator before dispatch. Prefer a few tasks with nonlocal invariants and meaningful correctness failures over many trivial edits.

For the controlled comparison, require the delivered modification in the assigned representation. Give all arms equivalent external specifications, tool availability and test access; do not equip one arm with an extra detailed explanation of the solution. Assembly variants may need shared ABI and ISA documentation. Distinguish the cost of learning unfamiliar experimental syntax from the intrinsic value of a representation (provide minimal examples/documentation, record ramp-up).

The typed representation's mechanical constraints are an intentional extra aid; use an annotated-but-unenforced arm to separate that from textual guidance. For common correctness grading use independent behavioural tests and safety checks or a common formal contract as appropriate. Report stronger proof/type guarantees separately; do not claim equally strong assurance merely because all arms pass finite tests. For proof-required tasks, arrange an equivalent externally checked theorem and comparable trust assumptions or explicitly limit the comparison.

Include an unconstrained arm or a follow-up where agents may translate to another representation. Record what they actually choose and what they preserve. This tests preference and interchangeability rather than performance under an artificial restriction.

Measure correctness, verification success, time, cached/uncached inference counts, number and nature of failures, required context, implementation performance, code size, generation cost and repair work. Use the frozen input identities, independent sessions, proof grading and measurement discipline of 20–22. Do not use line count to compare representations with different syntax as a proxy for complexity.

## 24.4 — Explicit decisions versus generated implementations

For one promising low-level kernel, reconstruct a sequence of important compiler transformations leading to good code. Compare:

- Ordinary optimiser output.
- Directly written transformed representation.
- A retained set of explicit constraints or directives.
- A minimal replayable transformation sequence, if practical.

Determine whether annotations can refer reliably to transformed values/operations (use semantic matches or handles produced by earlier steps where relevant). State which directives are guarantees and which are merely preferences. Observe how much backend work remains and whether code quality and generation time are competitive. Do not insist on identical register allocation or instruction sequences if equivalent efficient code results.

Introduce a small semantic or target revision and test whether the representation, constraints or recipe can be repaired/reapplied. If a directive cannot be made robust, retaining the generated implementation may be the better choice. If the simpler source suffices, record that as a positive result rather than adding machinery.

## 24.5 — Deliverables and decision

Retain the representations, precise semantics/checker or tool configurations, valid and rejected examples, agent tasks and submissions, grading evidence, lowering/assembly examples and performance/generation records under `experiments/24-typed-low-level/`.

Answer:

1. Which aspects of working in assembly were actually difficult for agents? Which were improved by symbolic structure versus mechanical type/property enforcement?
2. Can a typed low-level representation express consequential performance decisions without weakening important guarantees?
3. Is it easier to develop, verify and maintain the executable computation there, or to generate it from another representation?
4. Can constraints/recipes preserve enough control to generate efficient code repeatedly, or is retaining explicit lower-level code preferable?
5. Which deficiencies are fundamental, which reflect current tooling, and which remain unresolved?

Use the findings to decide whether a language extension, typed assembly layer, transformation facility or existing source ecosystem is worth further work. A useful negative result is that ordinary typed source with a few intrinsics remains the best trade-off.
