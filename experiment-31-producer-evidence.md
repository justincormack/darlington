# Experiment 31 — Who should establish the meaning of machine state?

**Can an implementation author supply a few facts about a loop more cheaply than a checker can recover them from the executable, once we charge for tying those facts to the actual instructions and validating them?**

[Experiment 30](experiments/30-machine-code-correspondence/report.md) left this question open. All six checkers ignored the optional hints. All missed the same scaled counter. One [additional rule](experiments/30-machine-code-correspondence/rescue.md) recovered the three related workers, with or without a hint. In two other workers the checkers could show a register was unchanged yet disagree about whether they had established the [meaning needed by cleanup](experiments/30-machine-code-correspondence/review.md).

Run the **same validator on the same linked bytes** with different sources of candidate facts. Hold the required argument fixed from ABI entry to return. The primary outcome is cumulative effort to deliver the same audited coverage across independent workers and a change of lowering. Record whether supplying information saves work, moves it to the producer, or rules out useful implementations.

## 31.1 — Separate three jobs

The implementation author knows the logical work already done. The compiler may split a variable, change its units, move it between registers or eliminate it. The consumer needs evidence about the locations actually used at each boundary.

1. **Describe the invariant.** While writing the worker, record a few logical relationships at the loop header and handoff to cleanup. Freeze them with the source before viewing its generated code.
2. **Bind it to machine state.** Identify how the linked implementation represents those quantities. Record the origin and cost of each binding. An author who reads disassembly to fill in register names has done some reconstruction.
3. **Check the claim.** Starting from the public calling convention, establish initialisation, preservation, progress, exit and actual consumption of the result. No proposed equation, role, branch target or extent is trusted.

For example, the [old counter](experiments/30-machine-code-correspondence/Counter.lean) counted groups of four words, while one iteration consumed eight. An author might supply `remaining_groups = 2 * floor((n - i) / 8)`. A particular build might hold that count in R10 and preserve a separate remainder elsewhere. The validator must check the setup arithmetic, decrement, flags, branch and remaining work. A different build might compare an advancing pointer against an end pointer and have no such count.

Use this example and one [omitted cleanup length](experiments/30-machine-code-correspondence/roles/protocol.md) to calibrate the protocol. Keep these exposed cases out of the results.

## 31.2 — Fresh workers

### Primary operation — count bit changes between adjacent words

Implement one leaf function taking a pointer to n unsigned 64-bit words and n, returning an unsigned 64-bit count. For n = 0 or 1 return zero. Otherwise return

```text
sum(popcount(x[j-1] XOR x[j]) for 1 ≤ j < n)
```

There are n − 1 adjacent pairs for nonempty input. There is no comparison against a fictitious initial zero. Bound n by 131,072, so the result fits easily. Use the Experiment 30 System V x86-64-v3 target, ordinary element alignment, readable input of exactly n words, no heap or persistent state, at most 4 KiB of stack and no writes to caller buffers. Empty input permits no input load.

For n > 0 and 0 ≤ i < n, a possible invariant after i pairs is that the partial sums jointly count the first i transitions and the carried word is x[i]. The next group of k pairs needs x[i] through x[i+k], including the pair crossing the previous block boundary. Check equivalent representations such as reloading the overlapping word, a biased pointer, separate accumulators or a saved remainder. A proof can use symbolic per-pair contributions. It must establish that the two inputs of each XOR are the right adjacent words and that each pair contributes once.

This operation tests a data value carried across iterations as well as counters and pointers. A worker can get the loop trip counts and bounds right while silently dropping one transition per block.

### Transfer — construct a bitmap prefix index

Use the construction in [Experiment 29's bitmap model](experiments/29-portable-verification/proofs/models/Bitmap.lean). Given up to 8,192 words and disjoint scratch with n + 1 writable u32 slots of arbitrary initial content, write zero at slot 0 and the cumulative population count through word j at slot j + 1. Require every slot, including the empty-input result. Use the same target and stack limit, permit writes to scratch alone outside the stack and return no value. This adds a second cursor with a different element width and an observable store at every step. Reuse the range and construction results. Leave query processing out.

### Corpus and exposure

Use two public development workers, then at least six independently authored primary workers in three matched blocks and two transfer workers, one compiler-lowered and one assembly. Pair one compiler-lowered worker and one assembly worker in each primary block. Include ordinary optimised Rust, hand LLVM IR and hand assembly across the blocks. Balance carried versus reloaded words, traversal and unroll choices across representations where feasible. Include a simple scalar control. Hold back at least one combination of state representation and traversal from checker development.

Give producers the same specification, oracle, target, public examples and implementation budget. Record common source authoring separately. At source freeze, pause implementation work for one separately timed recording session. Archive that record before the first build. Charge any failed builds and revisions, and label any later additions as post-build work. Assembly authors naturally see their own register choices. Report their results separately. No checker-specific source edits or privileged inline markers in the fixed comparison.

Freeze all generated workers and their ancestry before scoring. Count independent authors as units, keep derivatives together and retain failed builds and unsupported forms. Report diversity of actual loops after lowering. If two strategies collapse to identical code, record the convergence. Keep the primary corpus independent of which checker accepts a worker or how fast it runs.

## 31.3 — A paired comparison of candidate facts

Give every route the same ABI, specification, executable, decoder, common loop locator, allowed arithmetic, diagnostics and validation rules. Keep source, evaluator maps and other routes' attempts out of the reconstruction packets. First measure the locator's unaided success. Give all routes the same region boundaries for the main comparison and charge locating them once. The validator still checks control flow and that all reachable work is included.

| Route | Candidate information | Work to charge |
| --- | --- | --- |
| A · Automatic recovery | Infer relationships and locations from the linked program alone | Inference machinery, search, validation and failures |
| B · Independent reconstruction | A fresh maintainer can propose or repair facts using only the executable and common materials | A plus maintainer time and rechecks |
| C · Producer equations | Supply the frozen logical relationships. Infer their physical bindings automatically | Recording, any extraction tool, mapping attempts and validation |
| D · Producer equations and bindings | Allow the producer to add register, stack or expression bindings after lowering | C plus inspecting the build, creating and repairing bindings and rechecks |

**B versus D is the main economic comparison.** Give each the same total allowance for additional author work, including D's pre-lowering recording. A versus C tests whether knowing the equations helps automatic discovery. C versus D prices help with binding. Start B from A's result and D from C's result using the same interface, diagnostics and permission to edit candidate facts. C and D start with identical copies of the single frozen record. Charge each route its full starting cost when comparing alternatives. Count shared work once in the experiment total. Isolate sessions and retain each route's own history.

B versus D also varies familiarity with the source. For one preselected compiler-lowered worker and one assembly worker, give a separate fresh maintainer B's allowance and the unannotated source as well. Compare with B and D. This small control estimates how much a reader can recover from ordinary source. For assembly it also checks the effect of access to labels and comments.

Start with small ordinary records beside the source. Allow expressions over lengths, progress, block size, base addresses, scaled counters, remainders, previously loaded words and accumulated contributions. A candidate may relate several physical locations to one logical value. Record where each assertion applies. Keep the expression vocabulary common to all routes. An unrepresentable fact is a measured coverage limit.

Instrument the validator so it must attempt the offered candidates first. Log which were consumed, contradicted, redundant or unsupported. Then permit ordinary automatic fallback within the remaining budget. Report both outcomes. On successes, remove the supplied facts, then remove just the counter, carried-word or cleanup relation in turn. Re-run with fresh caches. Count dependence only when removal changes coverage or measured work. Do not credit an ignored record for a successful check.

If practical, try one existing compiler output such as a variable location record as a source of candidate bindings. Verify it against the timed binary. Record missing or optimised-away locations. Count any rebuild and any change in generated code, and keep affected binaries outside the fixed comparison. No new compiler pass or general annotation language is required.

## 31.4 — Common admission and challenges

Freeze a small common checker and independent review protocol on the pilot. Reuse the instruction and branch reasoning from [Experiment 30](experiments/30-machine-code-correspondence/roles/review.md) where it applies. Keep candidate generation separate from checking. Only the evaluator may change validation rules, and only between registered comparisons. Preserve any original miss and rerun all routes on a changed checker.

Require a replayable argument for each successful delivery.

* Derive the first loop state from ABI arguments and actual instructions on every reachable entry path. Handle zero, short and exact-block calls. Show the invariant is satisfiable and sufficient. Never assume a supplied correspondence at entry.
* Establish the step for arbitrary states satisfying the invariant. Account for live aliases, partial writes, operand widths, loads, stores, actual flags, remaining capacity and termination. Check the units and any wrapping arithmetic in the emitted code.
* Establish the exit state and follow all cleanup paths through return, including the actual consumer of any preserved input base, carried word or remainder. Accept equivalent reconstruction if the consumer computes the value afresh. Require an explicit derivation wherever the value is used.
* Bind evidence to source, toolchain, flags, linked bytes and constants, contract, candidate record and checker revision. Verify unused declarations cannot mask a missing effect. Report the trust placed in the decoder, instruction rules and evaluator separately from Lean results and sampled execution.

Use an independent oracle, protected ends, ABI and stack probes and concrete traces at nominated boundaries. Include lengths around every block size, repeated words, alternating all-zero and all-one words, and inputs with the only transition exactly at a block or tail boundary. For the index, vary initial scratch and check every slot.

Cross wrong evidence with correct code and plausible evidence with wrong code. Include a wrong scale or unit, swapped live locations, stale register assignment, a missing remainder, an impossible invariant, an incorrect first or carried word, a dropped cross-block pair, a one-past read and a misplaced index store. Include harmless register renamings and equivalent arithmetic. Confirm the effect of each mutation independently. A bad proposal can be refused while another checked argument succeeds. Track acceptance of a false fact separately from acceptance of an incorrect program.

Retain established, contradicted and unknown outcomes at each boundary. No partial result qualifies as a complete delivery. A confirmed false acceptance disqualifies that checker version across routes. Preserve the counterexample, charge repair and repeat clean checks. If the full check stalls, report where the time went and publish conditional coverage separately.

## 31.5 — Durability, costs and decisions

Pilot five active minutes per worker for B and D, with checkpoints at one, three and five minutes. Allow up to one minute to record the logical facts for C and D. Deduct the actual recording time from D's five minutes. C gets no manual repairs. Set an equal total machine allowance per worker and route from pilot observations, including fallback and rechecks. Track diagnostic ablations separately. Freeze budgets, seeds, balanced order, cases, supported operations, splits and scoring before revealing held-out binaries. Run independent matched sessions and retain the first accepted record at each checkpoint. Charge failed attempts, actual producer time and machine waits. Keep the complete authoring and review logs.

After the first comparison, change the lowering of each compiler-generated worker using one preselected alternative pipeline or optimisation level. Hold source and logical descriptions fixed. For assembly, independently rename registers and reschedule a few independent instructions. Use a placement-only relink as a cheap control. Verify which changes actually alter state representation. Test old evidence unchanged, automatic rebinding and then budgeted repair. Never apply a stale success to changed bytes. Pilot two active minutes of repair per changed worker for B and D, each with its own prior evidence. Run the relink and changed lowering independently from the same initial record. Freeze the primary methods before the bitmap transfer.

Compare effort on the **same workers**. At each checkpoint show which workers each route delivered. For workers delivered by both B and D, report paired differences in time to first independently confirmed success, including review. Show one-sided successes and joint misses alongside those differences. A timeout gives a lower bound on the effort needed. Compare cumulative cost through the changed lowering in a fixed order, with and without route-specific preparation. With three small blocks, report disagreements and avoid population estimates.

Report the following for each route and matched block.

* complete audited deliveries against cumulative active seconds, time to common coverage levels and unresolved cases at the cap,
* preparation, recording, mapping, inference, failed work, validation, review and revalidation costs, with machine time, peak memory and available inference usage separately,
* which equations survived, which bindings changed and which supplied facts were essential under ablation,
* false acceptances, refusals of valid variants, and the scope and cost of any trusted steps,
* the fastest eligible worker at each budget against the fastest oracle-passing worker on the same reserved inputs. Remove any known incorrect worker from both rankings.

Use warmed shuffled paired measurements, two placements, independent inputs, absolute times and variability by class. Include short, tail-heavy and streaming calls. Time complete ordinary calls with no checker in the execution path. Rank each worker by its worst median paired time ratio to a frozen scalar baseline across classes and placements. Require admission at both placements for the eligible ranking. Retain binary identities and treat differences within measurement variability as unresolved. The performance comparison measures which implementations the evidence requirement excludes. Exclude common implementation work from route contrasts and show it once in the end-to-end account. Charge route-specific tooling once per observed sequence and show the marginal result with it already available.

Retain the registration, sources, producer records, candidate attempts, proofs, build identities, fault controls, receipts, raw costs, timings and report under `experiments/31-producer-evidence/`. Report all three matched blocks and the transfer separately. Avoid extrapolated payback.

Recommend keeping source-level equations if they reduce total work or expand dependable coverage across changed lowerings. Keep physical bindings only where producing and updating them earns back its cost. If a small reusable inference rule does as well, retain the rule. If validating a known relationship consumes most of the budget, that is the next problem to investigate.
