# Experiment 21 — Direct verification versus verified derivation

[Completed report](experiments/21-verified-development/report.md) · [Reproduction and evidence](experiments/21-verified-development/reproduce.md)

## Question

Does investing in a verified intermediate abstraction reduce the cumulative cost of developing and maintaining a family of efficient queue implementations?

**Hypothesis.** An abstraction earns its keep when it separates kinds of reasoning that change independently. A storage change should leave the argument about queue behaviour usable. A change to queue operations should leave the argument about storage usable. If both survive, combining independently verified changes should require little further proof work.

In [Experiment 20](experiments/20-intermediate-representations/report.md), all four agents given checked queue proofs reused the functional queue theorem. Mean time to first acceptance fell from 36.2 seconds with statements alone to 23.1 seconds with proofs. The cost of constructing that theorem was unmeasured. Also, the [functional model](experiments/20-intermediate-representations/ring/Steps.lean) contains the indexing algorithm, and the [array correspondence proof](experiments/20-intermediate-representations/ring/Control.lean) proceeds by induction over operations. Changing either can disturb more of the proof than expected.

One possible design proves queue behaviour against a logical store with read, write, bounds and capacity laws, then proves that each concrete store satisfies those laws. Keep this example out of the development packets. Let agents choose the boundary, discover its limitations and pay for changing it.

## 21.1 — Establish the queue family and common objectives

Start in Lean with a new queue task. Give every workflow the same external mathematical specification and API. Freeze the element domain, capacity domain, initial state, operation traces, observable results and final live contents. Specify empty and full behaviour, order, duplicates, and zero and unit capacities. Use an arbitrary-length trace contract so correctness after a wrap or a sequence of updates matters.

Use three required implementations, subject to a separate feasibility pilot.

| Implementation | Change from the baseline | Principal obligation |
| --- | --- | --- |
| R0 · flat circular array | Bounded wraparound arithmetic and a single backing array | Relate live slots and operation results to the abstract FIFO |
| R1 · blocked storage | Keep the logical circular addressing policy and split the backing store into blocks | Map logical slots to blocks and offsets, including a partial last block |
| R2 · masked indexing | Keep flat storage and replace wraparound arithmetic with masking where eligible | Establish the capacity condition and prove address equivalence |

R1 changes the physical representation. R2 changes the addressing algorithm. This distinction tests where the abstraction puts index reasoning. Check that delivered source implements each requested strategy. Leave internal interfaces, invariants and proof structure open. A contiguous unboxed store is a possible substitute for R1 if the pilot warrants it. Freeze the choice before scoring.

Compare all three on the same positive power-of-two capacities. Require the public API to cover arbitrary capacities, including zero. For R2, separately charge establishing eligibility, selecting the specialised path and retaining a correct fallback. Test the general domain as well as the eligible subset. Record whether the specialised implementation actually runs on eligible inputs.

Freeze baseline operations O0 and revised operations O1 before initial development. Under O0 enqueue rejects on full and dequeue reports an empty queue explicitly. Under O1 enqueue on a full nonempty queue replaces the oldest element and reports the displaced value. At zero capacity reject and leave the queue empty. Make acceptance and any displaced value observable. Keep the storage requirements fixed across these policies.

Pilot a second semantic change, batched dequeue, on separate instances. If feasible include it as a separate branch from O0 with a fixed budget. Specify removal of up to the requested count in FIFO order, including zero, oversized requests and batches crossing the wrap point. Allow composition of verified single dequeues or an efficient bulk traversal. Compare proof effort and native performance. Keep this result separate from the primary comparison.

### Calibration and controls

- Use independent pilot tasks to calibrate full development and maintenance budgets. Experiment 20 timed proof work on already written code. Check for immediate success and lack of progress.
- Prepare working implementations, proofs and negative grading controls outside the agent packets. Freeze the task sequence, eligible domains, workloads, performance thresholds and evaluator before dispatch. Keep later tickets and hidden tests unavailable until their stage.
- Supply common training workloads and measurement tools. Reserve independent traces varying occupancy, wraps, capacity, full and empty transitions and operation mix. Set attainable native performance objectives per contract and workload class. Include a control that checks the guard and fallback near powers of two.
- Use randomised complete blocks with independent starting sessions. Aim for four blocks of four workflows after calibration. Freeze the count, stopping rule, resource limits, concurrency, infrastructure replacement policy and any optional branches before scoring. Keep all outcomes. The independent unit is a development history. Its descendants share work.

Four blocks would give 16 histories, each with six primary deliveries and one direct combined-change control. That is 112 stage assignments before optional extensions. If the pilot indicates excessive cost, defer the optional extensions first and set the final block count before examining scored results.

## 21.2 — Build and verify the first implementation

Start each history from the same contract and standard Lean environment. Match budgets, tools, model settings and access to standard automation across workflows at each stage. Deliver R0 under O0. Supply no specialised queue solution, proof library or intermediate abstraction from Experiment 20.

| Arm | Assigned workflow |
| --- | --- |
| A · Direct | Develop an efficient implementation and prove the external contract directly |
| B · Verified reference | Construct and verify an executable reference, then independently implement each efficient variant and establish equivalence or refinement |
| C · Verified derivation | Construct a verified reference and derive efficient implementations through checked steps, designing reusable abstractions where useful |
| D · Unconstrained | Choose any workflow that meets the common requirements |

Allow all arms to invent and retain lemmas, abstractions and automation. Record assignment and actual practice separately. B and C can converge on the same solution. Retain the order of implementation decisions, intermediate sources and proof checks so the report can explain how each solution arose. Permit a single useful transformation and speculative benchmarks. Require checked evidence for each claimed refinement and its composition with the external contract.

**Meter construction from the first turn.** Record time and inference at the start and end of each work stage. Capture timestamped source snapshots, check results and commands at meaningful milestones, including the first executable version, first checked reference, reusable interface and proof, first verified target and first target meeting the runtime objective. Where possible use separate metered turns for independently authored components. Mark joint design and proof work as shared when it cannot be separated. Count it once. Apply the same record keeping to A and D, including abstractions discovered later.

Charge failed attempts, discarded implementations, local testing and restructuring to their history. Separate common specification and evaluator preparation from workflow-specific costs. Record any common infrastructure and its cost. No workflow receives a free verified reference.

## 21.3 — Add implementations under the original contract

Freeze a snapshot of every R0/O0 workspace, including incomplete attempts. From that snapshot develop R1/O0. Retain the resulting work when adding R2/O0. Require the earlier implementations and their proofs to continue to pass. Measure the marginal cost of each new implementation and any repairs to earlier ones.

Use continuation in the retained workspace with a common handoff policy. Preserve every earlier version. If a baseline is incomplete, allow the next stage to repair it within its budget and charge the repair. Do not substitute an evaluator solution or drop the history. Record blocked stages and missing deliverables.

At every subsequent change, after revealing the ticket and before editing, ask for a short prediction of which existing properties and proofs should survive and which need work. Compare that prediction with checked outcomes. Include the prediction cost uniformly.

## 21.4 — Change storage and operations independently

The primary comparison crosses R0 and R1 with O0 and O1. Both single changes must start from the **same frozen R0/O0 snapshot**.

| | O0 · reject on full | O1 · overwrite and report displacement |
| --- | --- | --- |
| R0 · flat | Initial delivery from 21.2 | Operation-only branch |
| R1 · blocked | Storage-only branch from 21.3 | Combined delivery in 21.5 |

Reuse the R1/O0 work already measured in 21.3. Fork the operation-only branch from the saved baseline with no access to the storage branch, its results or subsequent conversation. Give each branch the same original context and only its own ticket. Keep the R2 work out of this comparison. Use separate workspaces and fresh continuations from the same recorded handoff when a session cannot be forked reliably.

For the storage change, check whether the existing queue behaviour theorem can be applied unchanged to a new store. For the operation change, check whether existing read, write, addressing and capacity results still suffice. Record any new hypotheses, altered interfaces and reproofs crossing the expected boundary. A monolithic argument that is cheap to revise is a valid competing outcome.

## 21.5 — Combine the changes and propagate the revision

Measure two routes to the same R1/O1 delivery under the same final contract, representation and performance objective.

1. **Combine existing work.** Give the maintainer the common baseline and both single-change workspaces, with their evidence. Charge conflict resolution, proof composition, extra invariants, rechecking and performance recovery. Record what must change beyond the two independent edits.
2. **Develop the combined change directly.** Start an isolated continuation from R0/O0 with the combined ticket and neither sibling solution. Use the same incremental budget and grading rules. Keep the assigned workflow. Compare the cost of reaching R1/O1 directly with the incremental cost of integration. Also report total route costs and which other deliverables each route produced.

Measure the incremental saving from integration as the direct combined-change effort minus the integration effort, conditional on the same accepted R1/O1 result. Separately compare the full cost of both paths from R0/O0. The integration path includes R1/O0, R0/O1 and the merge. The direct path includes only the combined ticket. Neither path includes R2.

A cheap merge can follow two expensive branches. Use the combined-work route for the primary cumulative history. The direct route is a separate control and never contributes to that total. If either single change failed, retain the outcome and charge any recovery. Report successful composition of two already checked changes separately from recovery.

Finally give the maintainer the combined history and the R2/O0 work. Propagate O1 to R2, including its fallback. Require all three implementations to satisfy the new contract and rerun the original checks on the retained O0 versions. Report whether an operation change was proved once and reused or repaired independently for each implementation.

## 21.6 — Measure cumulative effort and proof reuse

### Acceptance and operational quality

Follow [Experiment 20's grading conventions](experiments/20-intermediate-representations/protocol.md) with an external contract covering the actual delivered source. Freeze allowed dependencies and axioms. Reject changed specifications, weakened input domains, unproved gaps and unsupported trust mechanisms. Test the grader against deliberately wrong implementations, including stale full-queue behaviour and an ineligible mask. Replay drafts in clean environments and verify the final submission separately.

Report two gates at every stage. First establish a checked implementation of the required strategy. Then establish whether that verified implementation meets the native performance objective. Retain proofs that miss the performance target. Record time to each gate, complete turn costs and delivery status at equal budgets. For time to a gate charge the full stage budget on failure. Report actual consumption separately and keep failures visible in every cumulative comparison.

Benchmark the actual delivered executables under identical compiler and target settings, using held-out inputs, warm-ups, shuffled paired repetitions, host controls and placement checks for surprising results. Retain source and binary identities, timings by workload class, code size and relevant allocation observations. State the trust boundary between Lean source proofs, checked transformations and measured native behaviour.

### Cost over the history

Plot cumulative cost and the marginal cost of each delivery in a common accounting order. The order describes when work is charged. The independent branches still start at the snapshots specified above.

| Milestone | Newly charged work |
| --- | --- |
| 1 | R0/O0, including construction of the reference, abstractions and proofs |
| 2 | R1/O0 and any shared interface changes |
| 3 | R2/O0, its eligibility proof and fallback |
| 4 | R0/O1 from the original baseline |
| 5 | R1/O1 integration of the two independent changes |
| 6 | R2/O1 and final family-wide validation |

Sum each unique work interval once, even when multiple descendants import its results. Charge repeated checking and actual repair whenever incurred. Keep parallel elapsed time separate from summed effort. Report proof-specific and total development costs, including design, implementation, proof discovery, failed alternatives, compilation, checking, benchmarking and maintenance. Keep human time, agent wall time, cached and uncached input, output tokens and validation compute separate. Record measurement uncertainty and gaps.

For each workflow compare the cumulative curves with arm A. For each cost measure report the earliest observed crossover at which comparable verified deliveries have recovered the initial investment. Check whether it persists through the remaining milestones. Repeat for verified deliveries meeting performance objectives. Show individual histories and variation across blocks. Report missing crossovers or unequal deliverables explicitly. Avoid extrapolating a measured payback beyond the observed history.

### What actually survived?

For each change inventory the relevant prior results, their roles and assumptions. Compare first accepted and final proof dependencies, declarations and proof bodies. Replay old proofs against the revised context where meaningful. Track results that still check but are no longer used separately from those that actually discharge a new obligation.

| Classification | Evidence |
| --- | --- |
| Unchanged | The same statement and proof are used directly |
| Reinstantiated | An unchanged generic result applies to a new implementation or instance |
| Adapted | A local change to the statement or proof is sufficient |
| Reconstructed | The argument is substantially proved again |
| Invalidated | The changed requirements defeat an assumption or make the old conclusion insufficient |
| Obsolete | The new implementation no longer needs the property |

Record both the fate of an old result and the work on its replacement. Trace direct and transitive dependencies, distinguish references in types from proof bodies and review source for independently reconstructed arguments. Compare the pre-edit predictions with the actual changes. Report where the queue argument, storage correspondence, index arithmetic or their interfaces forced work elsewhere.

Judge compositionality from what survived **and** the incremental work needed to integrate and propagate changes. Separate the value of discovering an invariant, proving it once and reusing it under new conditions. A large number of unchanged lemmas alone says little about the cost of the remaining obligation.

## 21.7 — Decide what warrants replication

Publish the contracts, frozen assignments, branch ancestry, forecasts, work records, sources, proofs, grading scripts, native measurements and cumulative results under `experiments/21-verified-development/`. Explain where the chosen abstraction succeeded or failed and whether its construction cost was recovered.

If the queue results warrant a further comparison, test advance knowledge of reuse. Tell one group that several implementations will be required and give another only the initial delivery. Withhold exact changes from both. Measure the cost of designing for reuse up front versus extracting an abstraction later. Keep this comparison separate from the primary histories, where agents receive only the current ticket.

Replicate the most informative finding on compaction for local lemma reuse or packed sets for strong library support if justified. Review the evidence before revising [Experiment 22](experiment-22-verified-optimisation-search.md) or the [typed representation proposal](experiment-24-typed-low-level.md).
