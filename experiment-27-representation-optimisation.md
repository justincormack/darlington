# Experiment 27 — Representation and optimisation: where should agents work?

**Are high-level representations better for discovering different strategies and low-level representations better for refining them? Does mechanically checked low-level structure change this trade-off?**

The preceding experiments mostly used ordinary source languages. [Experiment 24](experiments/24-typed-low-level/report.md) stopped before building a typed machine-oriented representation because a concrete resource gap was repairable at the caller boundary. That was a useful choice for that experiment but does not answer whether a different representation improves agent work. [Experiment 25](experiments/25-verified-exploration/report.md) also found that a verification-friendly parameterised loop could retain unwanted policy tests in native code; explicit specialisation sometimes made the code slower, and a literal loop could reuse the invariant.

Test representations as environments for different activities, not just as compiler outputs. In particular test the possibility that agents can work very effectively in assembly, and whether retaining types, modularity and enforcement makes it more useful.

## 27.1 — Questions

- Does level of abstraction change the frequency and quality of structural discoveries, local refinements, semantic changes and correctness arguments?
- Does a machine-oriented typed representation retain the advantages of assembly while preventing useful classes of errors?
- Is any advantage due to the availability of information, the ability to enforce it, or the underlying level of representation?
- Does one representation dominate, or is there a measurable interaction between representation and activity?

These are independent questions. Lower-level code might permit a wider set of instructions than source but hide the opportunity for algorithmic change. A high-level language may express an operation but depend on unpredictable compiler recognition. A checker may reduce invalid candidates but increase time or constrain exploration. Do not assume any of these outcomes.

## 27.2 — Choose tasks and construct matched representations

Select at least two computations with measurable scope for both structural and local changes. Prefer one small but nontrivial kernel and one moderate multi-function task with an actual calling boundary. Reuse the scan, compaction, capped encoding or lookup problems where useful, but do not limit the comparison to loops already exhausted by previous agent work. Candidate kernel: stable compact-and-sum over fixed-width words with tail and ownership cases, or a bitmap/range-query operation with scalar and SIMD alternatives. Candidate modular task: batched lookup or block-processing pipeline with independently deployed callers and a data-layout or buffer contract. Use the same pinned host ISA for all native runs. Use ordinary Lean or Rust as the high-level implementation; keep the independent contract and oracle in Lean where practical.

Define the mathematical computation, word arithmetic, supported size domain, alignment, buffer extents, aliasing, output order, observable side effects and calling obligations. Specify which conditions are guaranteed by the caller and which require checking. Include cases where the caller stops providing an optional property. Do not silently strengthen a precondition in one representation to allow a faster implementation.

Prepare matched implementations of the same initial algorithm and, where possible, equivalent local implementation choices. Do not compare a naive high-level specification with aggressively optimised assembly and attribute the resulting gap to representation. Supply an equally meaningful competitive starting point in every arm; include a second starting strategy if feasible. Record baseline performance, size, generated C/IR/assembly, and differences that cannot be eliminated. Use within-baseline improvements as well as absolute performance against a common reference.

### Proposed representation arms

| Arm | Material and editing environment |
| --- | --- |
| H · high-level typed source | Idiomatic executable code with the independent specification, ordinary language typechecker, standard compiler. Consider abstract reference versus explicitly optimised source as a secondary matched comparison. |
| M · typed machine-oriented code | Explicit operations, control flow, layouts, word/vector types and memory operations, with a defined lowering to the pinned machine. Use an existing suitable representation/toolchain where practicable. |
| A · ordinary assembly | Native assembly with meaningful symbols, function boundaries, calling contract and independent specification. Normal assembler and executable tests. |
| S · structural information | Same assembly (or same low-level editable IR as T), plus readable types, memory extent/alignment, register roles, basic-block and interface invariants. Information is advisory, not mechanically enforced during work. |
| T · checked structural information | Identical editable text and annotations to S, but a mechanical checker provides diagnostics/enforcement of the chosen properties. |

H/M/A compare languages/representation bundles. S/T isolate enforcement: use the same notation, starting executable, contract, annotation content, assembler/lowerer and ordinary testing scaffold. If S/T use a textual typed assembly sidecar or a small restricted instruction representation, preserve executable equivalence when metadata is erased. Do not attribute the effect of a richer syntax, prewritten proof or extra documentation to checking. Supply all arms the same essential functional contract, caller assumptions and benchmark access. Include a no-annotation comparison only if it does not remove information necessary to act.

### Minimal typed low-level mechanism

Do not make measured research conditional on inventing a general-purpose language, compiler or complete machine verification. Start from a restricted subset with an actionable property or two. For example a native loop operating on read-only input and uniquely writable output, with explicit index/extent relations, alignment and register widths/definedness. Include module boundaries or call-clobber rules if tractable. Prefer a checker over the existing textual representation plus a simple annotation format, or an existing low-level checker with matching semantics. LLVM-style IR types alone should not be taken as proof of bounds, provenance or alignment. Record exactly which properties a chosen system enforces. Consider a small Lean operational model/certificate for selected low-level code, without claiming end-to-end correspondence unless actually proved.

Calibrate the checker on valid alternatives and deliberately incorrect ones (wrong tail, incorrect extent, misuse of alignment, overwritten live register, broken caller assumption, unsafe alias). Include correct implementations with different algorithms to test expressiveness and false exclusions. Define the trusted instruction semantics, lowering/assembler, runtime/ABI assumptions and unchecked operations. Unknown is not a proof of safety. An unsupported instruction should produce a documented unknown or be outside the frozen grammar. Do not make T a weaker optimisation environment by silently removing primitives accessible to S. Include aligned/unaligned alternatives, or use the same restricted grammar for the matched S/T comparison and report broader native comparisons separately.

For T choose one primary treatment: enforced admission for scored candidates. A diagnostic-only variant can be a smaller secondary study. Finish all comparisons on a common independent eligibility gate (functional correctness, native tests and the same resource/checked-property objective where independently evaluable). Post-hoc checking of S is useful for detecting failures. If only T can establish a universal theorem because the proof representation differs, report it as an additional assurance outcome rather than merely calling all other arms incorrect.

Charge construction, authoring annotations, checker work, preparation and maintenance. Shared setup helps isolate editing effectiveness but is not free in a proposed workflow. Require the representations and toolchain to be reproducible and inspectable. Put a bounded pilot on this work; if a checker cannot support a meaningful matched subset within that budget, report the limitation and still run a representation-only comparison with clear scope. Do not skip the language-level question simply because ordinary source can solve the example.

## 27.3 — Tasks: distinguish discovery from refinement

Prepare separate tasks and sessions. Do not let a successful earlier scored agent solution give one later task a free start. Hold out inputs, change requests and where possible a second implementation family.

1. **Understanding.** Explain the strategy, identify invariants, resource behaviour and preconditions; predict what changes when caller assumptions vary. Use questions with independently checkable answers, including misleading plausible ones. Assess correctness of conclusions rather than prose length.
2. **Structural optimisation.** Seek a materially different algorithm/traversal/representation improving a workload objective under a fixed contract. Permit substantial changes within the assigned representation. Count strategy discoveries using definitions independent of performance, as in [Experiment 26](experiment-26-diversity-density.md). Record proposals that the representation cannot express or the agent cannot implement.
3. **Local refinement.** Keep the algorithm and layout fixed. Target instruction selection, branch structure, unrolling, register/stack use, scheduling, bounds check removal or vectorisation where compatible. Freeze allowed structural invariants and check for escapes separately. Use a starting implementation with genuine residual opportunity in every arm; do not create an assembly arm that has already received all optimisations under test.
4. **Semantic maintenance.** Make a modest meaningful change (e.g. bounded result counts, changed arithmetic or a new caller mode). Preserve the interface/observables not explicitly changed. Include one case affecting a previously valid conditional optimisation. Grade both behaviour and preservation of prior guarantees.
5. **Correctness.** Establish the changed implementation against the common contract. For a selected task compare direct proof/equivalence, local certificate reuse, and the guarantees already provided by the type system/checker. Record proof coverage and correspondence, including exactly which machine properties remain trusted. A successful test is not a universal proof.

Run structural discovery and local refinement as the primary balanced comparison. Understanding, maintenance and correctness are secondary but important to avoid judging representation on performance alone. Choose a tractable subset of tasks and arms rather than running an underpowered full factorial. Predeclare the primary contrasts H vs M/A for discovery/refinement and S vs T for checked information. Use at least three fresh agent sessions per primary cell where feasible. Randomise assignments, use matched tool access, same model/settings, comparable prompts and same resource/time budgets. If starting source is allowed to be translated for analysis, require final edits/delivery to remain in the assigned representation; record translations as investigation work. Free switching is explicitly deferred to Experiment 28.

Use identical evaluation workload splits, reference implementations and semantics. In high-level arms the existing compiler remains usable; record whether inspection, hints or explicit source changes were used. Distinguish the agent's ability to express a desired optimisation from the toolchain's ability to generate it. Inspect representative emitted code; compare literal output, C/IR, and machine-level differences rather than relying on a source hint. Where possible compare high-level and low-level encodings of a matched optimisation using the same backend or direct native equivalent. A language/toolchain bundle comparison does not isolate pure syntax.

## 27.4 — Outcomes and analysis

The central prediction is an **interaction**: high-level representation yields more valuable structural discoveries, lower-level representation yields better local refinements, at comparable cost. The opposite, a single dominant representation, or no material difference are plausible. Estimate per-task distributions and matched within-block contrasts; do not average away a reversal between discovery and refinement.

Report:
- eligible delivery rate and performance against common reference, baseline and best observed representation-specific result;
- distinct structural strategies, local variants and linked workers, diversity independent of performance;
- time, active inference tokens, generation/build/check/benchmark costs, setup and repair costs;
- attempted changes that could not be expressed, failed builds, invalid programs, missed or rejected useful candidates, and proof failures;
- effects of enforcement on invalid proposals, repair latency and final assurance, controlling for information;
- reachable code size, resource bounds, and exact statement and strength of checked properties;
- where agent inspection found a useful opportunity but lowering or missing representation mechanisms prevented it;
- whether the lowest-level form loses useful modularity or makes change local and explicit.

Use independent oracle checks including edge cases, hidden inputs, caller state, aliasing and tails. Measure warm steady-state and fresh-process separately, shuffled paired trials, placement/sibling checks and practical equivalence margins. Freeze checkpoints and nominations on public evidence. Match performance across workloads, and charge dispatch/preprocessing shifted across the interface. Keep unsuccessful sessions and report ceiling effects. Distinguish same-host evidence from claims about other ISAs, workloads or models.

## 27.5 — Deliverables and decision

Under `experiments/27-representation-optimisation/` retain the selected source/representation pairs, semantics and annotation/checker definitions, proof/certificate scope, negative and positive controls, frozen protocol and assignments, task packets, agent records, builds and fingerprints, raw data, reproduction instructions and report. Include examples where the representation revealed or obscured a useful opportunity, and the smallest tooling change that might remedy it.

A result favouring low-level types only when enforcement is enabled is different from one favouring low-level structure with advisory information. A checker that does not fire in live work has not demonstrated repair benefits. A high-level arm that cannot reliably realise a desired instruction choice is evidence about the representation/toolchain bundle, not about the agent's conceptual understanding alone.

Run independently of [Experiment 26](experiment-26-diversity-density.md). The results will inform [Experiment 28](experiment-28-cross-representation.md), which compares single-level optimisation with switching representations and carrying evidence across them.
