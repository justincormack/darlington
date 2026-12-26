# Experiment 32 — Reusable semantics for checking vector implementations

**Can reusable, checked machine-operation semantics make it substantially cheaper to establish the correctness of independently generated vector implementations?**

[Experiment 29](experiments/29-portable-verification/report.md) reused the same mathematical permutation theorem on 46 packed binaries, but the original checker could connect that theorem to none of their actual loops. [Experiment 30](experiments/30-machine-code-correspondence/report.md) improved local correspondence coverage to six of seven independently selected representatives, with subsecond checking after substantial construction and review. [Experiment 31](experiments/31-producer-evidence/report.md) found that routine producer annotations did not recover their recording cost. After addressing several scalar inference and modelling gaps, ordinary Rust vector output remained unsupported in two cases. Review took more time than either checking or manual reconstruction.

The hypothesis here is that encoding the *meaning of operations* once, and composing their checked effects with reusable mathematical arguments, may be more valuable than organising proofs around a fixed family of implementations. An agent should remain free to choose instructions, traversal, register allocation and representations. The checker should establish what the resulting executable does rather than recognise one favoured instruction template.

This is also an opportunity to distinguish a reusable **trusted symbolic interpreter** from a **checked validation mechanism**. A fast interpreter with extensive unverified code may require repeated independent review. A small checked kernel could reduce that burden, but this must be measured rather than assumed.

## 32.1 — Questions

1. Can a small instruction-semantics library cover materially different vector implementations, including compiler-generated output that was not used to design the library?
2. Is proving the effect of individual operations and compositional rules cheaper, in total and marginal effort, than establishing each loop's correctness separately?
3. Which gaps in coverage come from instruction meaning, data-flow/loop-state recovery, ABI/entry/exit reasoning, or the connection to the mathematical specification?
4. Can checked certificates reduce the amount of new argument and independent review needed for each new implementation or changed lowering without reducing assurance?
5. Does stronger admission exclude good measured implementations, and can a targeted rule extension recover them economically?

Do not require every program to be vectorised. Do not claim a general verified x86 interpreter or compiler. The primary outcome is the cost and coverage of establishing a specified correspondence claim about **fixed executable implementations**. This is not a search for the fastest new kernel.

## 32.2 — Corpus and scope of claims

Start with the existing x86-64-v3/AVX2 host, pinned toolchain and callers from Experiments 27–31. Reproduce prior results before extending coverage. Use three related but distinct computations where feasible:

- **Adjacent-word transitions:** the [Experiment 31](experiments/31-producer-evidence/report.md) contract, including contributions from adjacent words across vector/lane/block boundaries, wrapping/width semantics, tail and short inputs. Use the two known AVX2 Rust lowerings (R1 and R3 at O3) as development diagnostics, not blind held-out successes.
- **Stable compaction and sum:** Experiment 29/30's ordered four-word permutation and modular accumulation. Include vector masks, valid table bytes, widening, lane permutation, actual store extents, count and tail. Include the alternative output contract that prohibits writes beyond the committed count, with appropriately different valid implementations. Never silently strengthen a caller's available buffer.
- **Bitmap prefix construction or range counts:** vector popcount by an appropriate lane rearrangement/reduction, and scalar carry/partial-word cases. Distinguish indexing from scanning, and preserve scratch/caller semantics. This can serve as an independent transfer task rather than a large second study.

Choose a bounded subset of operations from real disassembly. Include at least two distinct instruction sequences for a common mathematical operation (e.g. nibble popcount plus reduction, byte/word lane rearrangement, or masked vector accumulation). Include independent unroll widths, register assignment, compiler optimisation routes and explicit assembly. Vary layouts and block boundaries only where the specification permits. Preserve scalar, hybrid and unfamiliar but correct implementations, not just expected positives.

Freeze a development set, independent implementation-family holdouts, and transfer task **before** authoring the reusable semantics and proof automation. Separate known earlier failures, implementations previously used to construct a checker, same-ancestry changes, genuinely independent implementations, and entirely new operation sequences. Because earlier corpus may be familiar to investigators, commission several fresh sources (e.g. 3–5 per primary task, some ordinary Rust and some explicit IR/assembly) using frozen contracts and no preferred vector idiom in the prompt. Compile/lower only after source freeze. Keep selected challenge binaries and fault controls blind to authors. Do not count two placements of the same worker as independent proof successes.

Aim for one substantial primary claim, a few dozen distinct linked workers if the existing corpus makes that cheap, and a manageable fresh transfer set. Restrict to instructions and ABI cases that occur in the frozen task; include unsupported operations and real failures rather than changing the task to make them disappear.

Separate these levels of evidence for each exact binary:

| Level | Claim |
| --- | --- |
| Expression | A decoded vector instruction/short sequence computes a stated bitvector/lane expression under explicit premises. |
| Local group | One complete vector block or unrolled iteration extends the committed mathematical prefix correctly, with specified memory effects and continuation. |
| Function | Entry establishes the loop premises, every path maintains them, tails and return are correct, and specified resource/ABI/buffer conditions hold. |

Primary target: local group correspondence on the same fixed claim for all routes. Include a balanced smaller full-function cohort, with explicit entry and cleanup, to prevent a fast local checker being misrepresented as verifying a program. Use a precise independent mathematical contract in Lean. Native execution tests are complementary, not evidence of universal equivalence.

## 32.3 — Construct a small reusable semantics and certificate layer

Use the existing Experiment 30/31 symbolic checkers and Lean proofs as common starting infrastructure. Audit the exact semantics and trust assumptions before extending them. Prefer a modest checked layer in Lean, or a small proof-producing translator whose output is independently checked in Lean, over building a general-purpose new instruction language. Reuse established bitvector libraries where appropriate. Pin their versions, report construction effort, and do not give inherited semantic proofs free credit in whole-system accounting.

A possible layering:

1. **Concrete instruction effects:** define fixed-width register, flag and relevant memory semantics for the bounded subset. Model the exact vector widths, lane order, signedness, zero/upper-half effects, saturating versus wrapping arithmetic, immediate and variable shift/permute semantics, and memory access width where used. Separate scalar and vector aliases/partial writes. Specify behaviour for unsupported modes. Validate instruction meanings against an independent reference (architecture documentation, a different model where available, and native executions for sampled cases).
2. **Compositional expression rules:** show that a sequence of these effects implies an abstract operation on the relevant input lanes, e.g. a permutation, adjacent-pair differences or a population-count reduction. Use symbolic variables and explicit side conditions. Avoid enumerating arbitrary 256-bit inputs; exhaustive small controls such as the 16 mask rows complement proofs, not replace them.
3. **Data-flow and state correspondence:** connect actual decoded operands, register values, memory regions and control-flow edges to the expression. Check before/after state, carry, loop position and array provenance. A correct table alone is insufficient. Infer ordinary register roles and loop relations when possible; allow a small proposed invariant/certificate for cases inference cannot handle. Validate every premise on incoming paths, rather than accept a producer's equation as true. Keep unproved facts open.
4. **Specification composition:** reuse the prefix/iteration theorems to combine groups, tails and returns. Require the exact domain of the loop continuation, not just mathematically correct output on the iterations that happened to run. Account for bounds, write effects, stack, register preservation and caller assumptions to the extent specified.
5. **Receipt:** bind the accepted claim, decoded bytes or exact linked binary, code/data/relocation identities, contract, assumptions, decoder and checker versions, and case-specific evidence. Reject stale or wrong-build certificates. Keep audited common rules distinct from per-binary certificates. Hash matching supports freshness, not semantic correctness.

At each stage explicitly distinguish a proof of an abstract rule from proof that the checker/decoder actually applies it to the right instruction and state. If a fully checked correspondence kernel is too large, deliver a scoped kernel for at least one reusable vector idiom and the remaining trusted symbolic interpreter as a separate outcome. State the trusted base (instruction model, decoding, executable image, Lean, any SMT oracle, memory/ABI premises, extraction or compilation) and exact theorem. Do not claim that a Lean lemma proves x86 hardware or unverified Python. An SMT solver used without checked proof output is a trust assumption. Unknown must never silently become success.

## 32.4 — Negative and positive controls

Build a small independent calibration suite before scoring and keep additional blind mutations in reserve. Include:
- valid alternative lane encodings, alternative implementation sequences, unrolling and register renaming;
- swapped lane or half-word, wrong permutation indices, incorrect vector width or upper-lane treatment, shift/reduction and wrap errors;
- incorrect adjacent-word carry or missing final contribution, wrong loop count/branch/tail, off-by-one read/write extent, violation of committed-prefix store contract, wrong ABI state;
- correct local block with incorrect entry or tail, and wrong assumptions supplied to an otherwise correct block;
- unchanged mathematical table with incorrect actual address/use; invalid or stale certificates; malformed/missing bindings and unsupported instructions.

Controls should be independently classified relative to the **specific claimed scope**. A bad tail need not falsify a local-block theorem. A valid unfamiliar sequence must not be treated as incorrect simply because the checker cannot handle it. Record accepted valid, rejected invalid, unresolved/unknown, false refusals, and any false acceptances separately. Refuse a version with a demonstrated false acceptance within its claim; preserve the failure and new checker version. Use guarded native oracle, boundary, ABI and sampled trace tests as falsification, not proof. Fresh independent review should check both the semantics and its application, including the trust boundaries. Do not tune the checker on reserve faults and then count them as blind successes.

## 32.5 — Matched proof economics

Hold the executable definitions, exact linked workers, oracle, desired claim, mathematical lemmas, ordinary tools and allowed trust assumptions fixed where possible. Compare two main routes and a scoped assurance contrast:

| Route | Evidence policy |
| --- | --- |
| I · Independent correspondence | An agent establishes each worker's relevant expression/loop claim directly, with common existing models. May factor and reuse its own lemmas and tools. |
| R · Reusable rule library | An agent builds general vector semantics/composition rules, then applies them to independently generated workers and changes. Charge construction, failed designs, maintenance and application. |
| V · Checked certificate/kernel | On a matched subset, compare routinely interpreted symbolic rules with a small independently checked proof/certificate path for the same decoded effects and claims; distinguish strength of guarantee and trust. |

R is not supplied its completed library for free: use a measured construction phase and a separate reuse phase. If I independently develops a reusable library, retain that as a legitimate result and record the costs/actual mechanism, rather than prohibiting generalisation. Prefer three matched independent authors/blocks where feasible, with a smaller scoped V comparison rather than an unmanageable full factorial. Give comparable resource limits, time for proof/debugging and access to the same external checking interface. No evaluator-side correspondence solutions in fresh packets. Freeze outputs at common checkpoints and reserve before authoring. Include chronological changes and a fresh task, not just randomly scattered variants of the same function.

A useful mechanism diagnostic: provide the same exact IR/assembly and required logical state, vary only whether an already checked lane-rule/certificate is available. Measure marginal proof effort separately from the full search, and charge the actual authoring cost once on the cumulative curve. Include an unfamiliar implementation whose lane effect is known but whose loop invariant differs, to distinguish semantic reuse from memorising a whole function.

### Review and assurance accounting

Separate:
- semantic rule/model construction and initial independent audit;
- per-worker inference, candidate invariants, proof/certificate generation and check;
- repeated independent review of new rules, assumptions and per-worker mappings;
- compilation, extraction, native probes, setup and interpreter launch overhead;
- changes to the semantic library and invalidation/replay of prior receipts.

Compare current independent review practice with a proposed workflow that reviews reusable rule proofs once, then checks exact certificates for subsequent workers. Do not remove review from the stronger workflow unless what the review previously established is now checked; use a **blind independent audit of all scored claims (or predeclared sample with fault controls)** initially to establish comparable assurance. Report both actual study audit cost and prospective recurring cost, labelling any projected saving and the residual trusted claims. Count exact-byte unchanged builds separately from changed code; cached admission consumes no new proof-authoring work but checks freshness and assumptions. Repeat review for a changed semantic model even if the executable is unchanged. Do not treat common investigator preparation as free or declare break-even using unobserved savings.

At checkpoints record distinct accepted implementation families/workers, expression/group/function coverage, elapsed active work, available tokens and CPU, review effort, obligations still open, failures and extensions. Compare cumulative setup plus reuse at equal assurance and equal coverage, time to first useful result, and marginal cost for new worker/change. Compare against inherited-infrastructure costs separately. If one method verifies a weaker claim, show it separately, not as a faster proof of the same thing.

## 32.6 — Transfer and implications for optimisation

Freeze the finished common library and evaluate on the preselected independent vector lowerings, then allow a short recorded extension window. Record whether missing semantics, state recovery, control flow, memory reasoning or the mathematical invariant caused each miss. Report which rule changes generalise across workers and which are case-specific. Include both compiler/lowering changes and a new semantic task. A single post-exposure rule that repairs all known cases is useful diagnostic evidence, not blind generalisation.

Using the existing measured implementations, compare fastest tested choice with fastest eligible at each evidence level and deadline, including all relevant workload classes and resource limits. Recheck timings only where changed builds or rankings warrant it; use the existing paired placement/noise methodology. A choice admitted by one proof route and excluded by another must be reported along with its performance and guarantee strength. This is a retrospective availability study, not evidence that a live checker improves agent search. A small optional live trial may follow only if sufficient coverage and latency warrant it.

## 32.7 — Deliverables and decision

Retain under `experiments/32-vector-semantics/` the frozen contracts, corpus/splits and exact binary identities, semantics definitions and checked rules, statement of trusted components, inference and certificate code, negative/positive controls, independent reviews, cost and coverage ledgers, proof failures, raw checks and reproduction instructions. Include separate cumulative curves for construction, checking and review; compare equal claims and coverage. Publish reusable rules and representative unsupported operations, not just successful receipts.

The hypothesis has support if a modest audited/checked library reliably establishes the same or stronger claims on independently produced implementations with lower observed cumulative effort or substantially lower marginal/review effort over a realistic reuse horizon. If direct agents naturally build equally effective reusable machinery, if verification covers too little of the portfolio, or if the checked kernel simply shifts expensive work into semantics development, state that clearly. Identify which investment is worthwhile (instruction semantics, automatic state recovery, proof certificates, or a different representation). Do not require a general machine-language design to obtain a useful negative result.

This experiment can run independently of [Experiment 33](experiment-33-predictable-lowering.md). If reusable semantics become available later, test them as a separately costed follow-up for that study, not a prerequisite.
