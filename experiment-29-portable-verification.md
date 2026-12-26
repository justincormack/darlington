# Experiment 29 — Portable correctness evidence across optimisation strategies

**Can we keep the freedom to change an implementation while making its next correctness argument cheaper?**

Start with independently written workers. Change how they traverse data, encode a local operation or use the compiler. Find out which arguments still apply, which have to be rebuilt, and how much work it takes to connect them to the executable we deliver.

The primary outcome is **the best performance delivered to a common, independently checked standard at increasing total expenditure**. Include proof preparation, failed attempts and subsequent changes. First compare proof routes on fixed implementations. Then test whether access to reusable evidence improves what fresh agents actually deliver.

## 29.1 — Why this experiment

* [Experiment 25](experiments/25-verified-exploration/report.md) made checking additional members of a verified family cheap. A small portfolio sufficed for most of the measured decisions. Some useful improvements escaped the family.
* [Experiment 26](experiments/26-diversity-density/report.md) showed how early compiler rankings could discard a promising strategy. Keep structurally different alternatives available through evaluation.
* [Experiment 27](experiments/27-representation-optimisation/report.md) found the major strategies in Rust, LLVM IR and assembly. Its [Lean lemmas and native checks](experiments/27-representation-optimisation/evidence.md) give us a starting point for measuring what transfers between them.
* [Experiment 28](experiments/28-compiler-decomposition/report.md) found two builds that passed output tests and exceeded the stack budget. All six agents with pass control beat their paired inspection-only finalists under a restricted default. All six changed sources also qualified under full optimisation. The value of offering that control when full optimisation is available throughout remains open.

Prioritise three questions, in order.

1. At equal assurance, does reusing arguments across independently written implementations reduce cumulative verification effort compared with direct proof or a parameterised executable family?
2. Can we recheck the specific claims affected by a change of compiler pipeline, caller or data representation and detect when old evidence has become invalid?
3. With ordinary optimised Rust already available, do agents deliver better results if they can also change the pipeline or implementation language? What does portable evidence add to that freedom?

No compulsory translation stage, compiler-based pruning study or general-purpose intermediate language is needed.

## 29.2 — Cases and pilot

Keep the [Experiment 27 contracts](experiments/27-representation-optimisation/evidence.md), independent C caller and oracle, disjoint buffers, ordinary element alignment, System V x86-64-v3 target, no heap or persistent state, and 4 KiB stack limit. Pin the toolchain and record any unavoidable changes. Use the [Experiment 28 inventory](experiments/28-compiler-decomposition/data/cases.csv) and [agent deliveries](experiments/28-compiler-decomposition/agents/data/deliveries.csv) to select exact source revisions before new comparisons. Keep historical winners out of the open search packets.

### Primary case — stable compaction

Filter up to 131,072 unsigned 64-bit words by oddness. Preserve order and duplicates. Return the count and wrapping 64-bit sum. Initially the caller supplies n writable slots and observes only the retained prefix.

| Concrete change | Argument to try to carry forward | Work to check again |
| --- | --- | --- |
| Conditional to unconditional scalar stores | Ordered output and count | A rejected word may overwrite only uncommitted space |
| Unroll the scalar traversal | Composition of consecutive steps and modular sums | Group bounds, cursor advances and tail |
| Pack four words by SIMD permutation | Processed prefix and available output extent | Predicate mask, lane order, count, sum and wide store |
| Change table encoding from full indices to bytes or vice versa | Abstract permutation for all 16 masks | Row addressing, expansion, paired 32-bit indices and use by the permute |
| Implement one matched block in another representation | Same block contract | Calling convention, instruction semantics and connection to the surrounding loop |

Use at least one independently authored Rust pair and one matched Rust versus hand IR or assembly block. Select a small set spanning those decisions. Reusing compiler output unchanged is a replay control. Count a representation change only when someone edits or delivers the other form.

### Transfer case — bitmap range counts

Compare an independent range scan with building a prefix index once per call. This is an algorithm change. Both return counts in query order for valid half-open ranges over at most 8,192 words. Scratch has n+1 unsigned 32-bit slots with unspecified initial contents. Charge construction, dispatch and all queries on every call.

Try carrying the bit-count specification, interval decomposition, endpoint correction and result bound across the change. Prove the index construction invariant separately. The [existing prefix identity](experiments/27-representation-optimisation/Models27.lean) assumes correct prefix entries. Include empty and same-word intervals, overlapping and repeated queries, the endpoint at 64n without a one-past read, and wrapping intermediate arithmetic. Time both many-query and few-query calls. Keep the distribution used for the later workload change out of selection.

### Pilot and freeze

Use one scalar worker and one known packed block to calibrate checking and authoring time. Establish one concrete correspondence check and replay the stack controls in 29.4. Before scoring, freeze the workers and ancestry, obligations per strategy, permitted assumptions, checkers, proof dependencies, resource convention, budgets, input splits, nominations and decision rules. Reserve an independently written variant or encoding that the reusable library author has not seen. Keep the exact maintenance packets with the evaluator. Include the scalar predicate change as a control where switching representation should offer little benefit.

If a general instruction correspondence is too expensive, narrow to one complete block and state its entry and exit assumptions. If even that fails, report the missing connection and continue the model and resource comparisons separately. Do not describe the resulting performance curve as verified native performance.

## 29.3 — Compare verification routes on fixed workers

Give all routes the same specification, ordinary mathematical lemmas, target obligations, native harness and independent acceptance checker. Require the same claim for a given worker. Use fresh, independent sessions across routes. Preserve each route's work across its own sequence of deliveries. Repeat the primary contrast in at least three matched blocks, alternating the order of independent changes where possible.

| Route | Method | What the comparison measures |
| --- | --- | --- |
| I · Independent | Establish each implementation directly from the specification. Allow ordinary factoring and retain any lemmas the author develops. | Cost of direct verification and spontaneous reuse |
| P · Parameterised | Prove a reusable theorem about an executable family and specialise its parameters. | Marginal cost and coverage where family membership can be established |
| E · Portable | Prove a block or strategy contract and establish local refinement for separately authored implementations. | Cost of carrying an argument without requiring the same executable structure |

**Hold the executable fixed for the proof-cost comparison.** Freeze source, compiler settings and linked identities before assigning proof work. For P, show that the worker is the relevant specialisation or supply and charge a checked correspondence. If P can produce only a different worker, measure that implementation separately and mark the fixed case uncovered. Apply the same rule to repairs that change I or E's implementation. Retain the original miss. Compare generated code, dispatch, memory traffic and runtime when the resulting executables differ.

Use [Models27.lean](experiments/27-representation-optimisation/Models27.lean) as an explicit inherited control. In the cold comparison give everyone the specification and the same basic facts, then measure construction of route-specific artefacts in separate timed sessions. In the inherited comparison list exactly which existing proofs, generators and checkers each route receives. Do not price unknown historical work at zero. Equalise opportunities to batch checks. Report elapsed authoring, failed proof attempts, checker CPU and incremental versus clean validation separately.

For each change, retain the old and new obligation, premises, dependencies and artefact identities. Classify it as reused unchanged, instantiated with new evidence, adapted, replaced or obsolete. Count reuse only when the new checked result depends on it. A recompiled proof can be unchanged. A theorem can still be true while its premise no longer holds at this call site.

## 29.4 — Connect evidence to the delivered build

Keep a short record for each nominated worker. State the exact proposition, the artefact it covers, the checker or test, and all trusted steps. Record proved, mechanically checked within a stated scope, sampled, trusted and unknown claims separately.

| Layer | Required evidence |
| --- | --- |
| Functional meaning | Check the named model against the independent specification in Lean, including order, arithmetic and strategy invariants |
| Implementation correspondence | Establish the frozen local relation between that model and the actual implementation or extracted block. Identify unmodelled operations and caller assumptions |
| Resource and caller conditions | Check extents, scratch, target features, stack limit and ABI at the boundary where each is known |
| Compilation | Bind source, compiler and flags, intermediate inputs, object, linked code and loaded constants to the measured binary. Revalidate affected claims after lowering changes |

For compaction, start with [the linked table checker](experiments/27-representation-optimisation/tables27.py). It checks the used entries but assumes the right mask selects a row and the permute consumes it. Attempt to check that path from predicate bits through addressing and decoding to the ordered output lanes. Test both encodings against one abstract equation. For scalar workers choose the corresponding step and cursor update. For bitmap check a concrete boundary calculation shared by scan and index, and record which parts of prefix construction are connected only to the model. Freeze equally substantive obligations per strategy. A hash binds evidence to bytes. It cannot establish their meaning.

**Compiler intervention.** Hold the bitmap sources b2 and b3 fixed. Reproduce [the inlining and cleanup variants](experiments/28-compiler-decomposition/stack28.py), including the two known over-budget objects, scalar replacement alone after inlining, the remaining cleanup alone, combined cleanup and ordinary full optimisation. Record which functional proofs still apply and how much fresh work is required per binary. Compare a bounded static check based on [the earlier frame analysis](experiments/28-compiler-decomposition/agents/frames28.py) with [guarded-stack executions](experiments/28-compiler-decomposition/guards.py). Account for calls, saves, alignment, implicit stack accesses and the red zone under a stated convention. Unsupported control flow or an unrecognised stack update yields unknown. Distinguish detection of an excess from refusal to certify. Try a fresh build outside the calibration set.

Use a clean independent proof check with a frozen axiom policy. Reject placeholders, wrong theorem targets and stale bindings. Include a corrupted used table entry, swapped mask bits with a correct table, wrong lane expansion, faulty tail, missing capacity premise, bad endpoint and a resource certificate attached to the wrong build. Include valid encodings and harmless edits to expose false rejection. Record which layer catches each fault and any escapes.

**Common admission.** Freeze the minimum checked functional, local correspondence and resource obligations after the pilot. Apply them to every route and workflow, including fallbacks. Also require the native oracle, ABI, guard and resource tests. Failure or unknown on a required claim precludes qualification. Publish a separate tested-only curve and any stronger static or machine guarantees. If a resource check is sampled, say so even for an otherwise eligible worker. Do not infer an end-to-end machine theorem from these layers.

## 29.5 — Does the evidence improve optimisation search?

Start all workflows from the same competitive Rust source, ordinary full O3 build, public data, target, caller, objective and common acceptance tools. All can inspect final and intermediate output, use Rust intrinsics and hints, automate trials, write proofs and retain their own discoveries. Give everyone the same explanation of the obligations and the same access to compiler diagnostics. Keep the reusable solutions from 29.3 separate from the common checker.

| Workflow | Additional capabilities |
| --- | --- |
| A · Rust | Ordinary optimised builds, source edits and the common tools |
| B · Compiler and representation control | A plus explicit pass selection and ordering, editable LLVM IR and an assemblable block at the supported boundary |
| C · Control and portable evidence | B plus the reusable checked arguments and correspondence helpers from 29.3, with preparation and use charged |

B versus A measures the value of offering the combined controls. C versus B measures the additional value of the prepared evidence. Give B and C the same implementation choices and public feedback. Withhold winning implementations, previous timings and hidden inputs. If reusable material discloses a strategy, give all three workflows the same description and record that exposure.

Use at least three independent matched blocks per primary contrast on compaction, then a bounded transfer on bitmap. Randomise assignments and run order. Set equal short and longer deadlines from the pilot, allowing time for proof and repair. Give the agents the same verified fallback if one exists. Freeze one public nomination per deadline before hidden evaluation. A hidden miss remains a miss. Record whether the nomination improves upon the fallback and whether a tested faster implementation missed the proof deadline.

Log actual edits, pass choices, transitions, abandoned conversions and time spent checking. Replay each changed Rust source under ordinary full optimisation. Where feasible cross its chosen recipe with the original starter and remove the suspected key pass. For a delivered lower-level block, compare an equal-budget continuation from the same starting point in Rust and in the other representation. Include conversion, crossing the call boundary, revalidation and any fallback. If nobody switches, report the value of the offer and leave the effect of switching unresolved.

## 29.6 — Change one premise at a time

Branch each change independently from the same frozen delivery. Give matched maintainers the same starting worker and their own route's evidence. Ask them to identify affected claims before rebuilding, then compare their proposed checks with a full independent recheck. Charge the selective path separately from this evaluator audit. Record stale acceptances, unnecessary rework, correct retirements and recovery time. Use each workflow's own favourite only as a separate delivery comparison.

| Independent change | Question |
| --- | --- |
| Replace the filtering predicate | Do generic order and composition proofs survive a new mask calculation and sum? |
| Change the SIMD lane encoding | Can the same permutation theorem support fresh evidence about actual table bytes and consuming instructions? |
| Require unused output slots to remain untouched | Which unconditional or wide stores have to be replaced? Can the same prefix proof still be used? |
| Lower the stack allowance | Can a new bound be checked against the same binary without reopening functional proofs? |
| Change the bitmap query distribution | Does the preferred strategy reverse once construction is included, with no change to correctness? |
| Change only the compiler pipeline | Which arguments transfer and which executable checks must be regenerated? |

For the untouched-tail change, forbid writes to slots at or beyond the final count, including temporary writes later restored. Check the write extent argument and use targeted protected regions or store tracing on known-result inputs. A final sentinel comparison alone misses restored writes. For the stack change, choose the new limit on calibration examples before seeing nominees. Reserve the exact new predicate, encoding or combination of boundary conditions until the reusable library is frozen. Do not count replaying a known failure as discovery of a new one.

## 29.7 — Scoring and interpretation

For each task, choose the common full-O3 starter as the timing reference and freeze the required classes. At each expenditure checkpoint report the nominated eligible worker's worst class time ratio to that reference, absolute class times and qualification coverage. Smaller is better. At each deadline select the best publicly eligible result so far by worst class ratio, breaking ties by earlier acceptance. Score that nomination once on reserve. Plot missed deliveries explicitly. Also report time to first acceptance and to first competitive result. Keep fixed-worker proof costs separate from these search curves.

* Show cold cumulative costs starting with preparation, and marginal costs when the library already exists. Charge shared setup once per relevant sequence. Include authoring, conversion, generator or checker work, linking, measurements, inference where available, revalidation and maintenance. Preserve missing cost fields. Use matched active time as the primary budget and report machine usage separately. Compare equivalent budgets after charging route-specific preparation.
* Use independent held-out seeds, warmed shuffled pairs and at least two verified code placements. Record exact binaries, compiler versions, target, memory use, preprocessing, dispatch, sibling activity and variability. A competitive result takes at most 1.05 times the reference on every required class at both placements. Freeze repetitions and uncertainty rules in the pilot, and flag inconsistent placement effects as unresolved. Report all blocks and avoid pooling correlated deadlines as independent trials.
* Count structurally distinct strategies covered, opportunities excluded by proof or checker limitations, remaining correspondence gaps and the cost of stronger guarantees. Record whether a source, compiler or representation change actually improved delivery after its checks. Report observed cumulative savings or losses through the last change, without extrapolating hypothetical payback.

Retain the registration, packets, sources, models, proof dependencies, acceptance and fault controls, build identities, raw observations, costs, reproduction scripts and report under `experiments/29-portable-verification/`. Keep the infrastructure small enough to charge its construction. If resources are tight, protect the fixed-worker comparison, one real encoding transfer, the scan-to-index change and the stack controls before expanding agent search.

Recommend retaining an argument when it demonstrably carries across a substantive change and improves cost, coverage or assurance. Conclude separately on the value of portable evidence, compiler control and maintaining a second implementation representation. A successful proof of an abstract invariant with an expensive or missing link to native code is an informative limit on what Darlington should automate next.
