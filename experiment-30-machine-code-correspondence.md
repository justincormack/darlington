# Experiment 30 — The cost of establishing machine-code correspondence

**How much work does it take to show that a new machine-code implementation performs an operation we have already proved correct?**

[Experiment 29](experiments/29-portable-verification/report.md) found just two distinct permutation tables in 46 packed binaries. Lean checked both with one argument. The original checker established the complete local relation in none of the 46. A separate template recovered one earlier assembly implementation. Some misses occurred before the checker even found the loop.

We need to know whether the expense lies in finding the operation, recognising equivalent instruction sequences, checking their effects, or showing that the surrounding loop meets the premises. Each calls for a different investment.

The primary result is **the number of independently authored implementations with an audited correspondence argument at increasing cumulative cost**. Hold the machine code and required claim fixed. Measure initial construction, transfer without edits, and subsequent repair separately. A second result is how much of the measured performance available in Experiment 29 remains accessible at that standard.

## 30.1 — One operation and one common claim

Use stable odd-word compaction under the [Experiment 27 contract](experiments/27-representation-optimisation/evidence.md). Keep the System V x86-64-v3 target, ordinary element alignment, disjoint buffers, at most 131,072 input words, n writable output slots, 4 KiB stack limit and no heap or persistent state. Only the committed output prefix is observed. Fix the original predicate and store policy throughout the main comparison.

Start from the existing [Step specification](experiments/29-portable-verification/proofs/models/Spec.lean), [linked table theorem](experiments/29-portable-verification/compact/Transfer.lean) and [composition and sum lemmas](experiments/29-portable-verification/proofs/models/Bridge.lean). Keep the two table encodings. Vary the implementations consuming them.

The evaluator designates one complete iteration of the main packed loop in each worker, including every unrolled group and the continuing and exiting edges. Identify this loop independently before scoring, using the path processing the bulk of a large call. Freeze its extent, incoming state relation and expected successors. Confirm with a whole-call trace that this region runs and the proposed premises can hold. Keep the evaluator’s mapping private for unassisted runs. A single convenient permutation inside a longer iteration is partial progress.

Suppose i input words have been processed, c words committed, and the running sum is s. Let X be the next k words, with k a positive multiple of four and i + k ≤ n. Let Y be the odd words of X in order. Assume a valid prefix, c ≤ i, valid buffers, and the specified mapping from machine state to these quantities. For **all** such inputs and states, establish the following from the linked instructions.

* The loads obtain X. Each four-word mask uses the correct bits from that group. The computed address, load width, expansion and permute use the actual linked table. The paired 32-bit halves reconstruct the selected 64-bit words in order.
* The old committed prefix is preserved and the next committed words are exactly Y. Every write fits the permitted extent, including temporary writes and overlap between successive wide stores. Account for all other memory effects, alignment requirements and address arithmetic.
* The input position becomes i + k, the output cursor becomes c + length(Y), and the accumulated contribution becomes (s + sum(Y)) modulo 2⁶⁴. Multiple accumulators may represent the sum jointly. Preserve the live state required for the next iteration or handoff.
* The actual branch selects the specified successor. On continuation, the same state relation and room for the next iteration hold. On exit, identify the remaining input and live result locations.

For example, two consecutive groups may have masks 0000 and 1111. The first full store commits nothing. The second must start at the same cursor and replace it. Repeating one mask across both groups would miss a worker that advances by the wrong group's count. Check independent masks with arbitrary word values, using composition where possible. Enumerating 16 masks proves only the finite part of the argument.

Record the exact entry assumptions. Do not assume the mask, row address, cursor advance, selected summands or branch result being checked. Unsupported control flow, unexplained effects or a missing premise leave the claim open.

## 30.2 — Compare two ways to check the same bytes

| Route | How it works | Possible advantage |
| --- | --- | --- |
| T · Instruction templates | Extend the [fixed checker](experiments/29-portable-verification/compact/blocks.py) and [assembly adaptation](experiments/29-portable-verification/compact/assembly.py). Match instruction idioms with explicit operand, memory and control constraints. Allow parameters and shared subtemplates. | A few common loop shapes may be cheap to cover directly |
| D · Data flow | Follow definitions and uses through the decoded instructions. Track symbolic words, masks, addresses, committed ranges, cursor increments and modular sum terms. Check the effects against the same claim. | Independent scheduling, register choices and unrolling may need little additional work |

The old checker already tracks some symbolic values. Record what each route actually adds and where the approaches converge. Both may use the same decoder, ELF reader, Lean results, tests and earlier checkers. Replay the unchanged tools as historical controls and list any missing obligations under the new claim. Historical construction cost is unknown.

Run each **frozen checker** twice in independent processes on each evaluation batch. Disable sharing of per-binary results between the two runs.

1. Supply the linked executable, public ABI and contract alone.
2. Also supply a small sidecar identifying the loop header, back edge, candidate table address and live register roles. Generate it independently of either checker. Count the time to produce, review and update it.

Hints locate candidates. Check the proposed boundaries, instruction effects and constant references against the bytes. State which live-in meanings are conditional premises in both runs. Compare inferred and supplied roles with the evaluator’s independent mapping. A hint cannot introduce stronger assumptions. Include wrong hints and require either safe recovery or an explicit refusal. The paired comparison tells us how much a compiler, producer or agent could save by providing a little information. Include its cost in the assisted result.

For both routes retain a replayable record linking instruction addresses and operands to each obligation. Account for all reachable instructions in the region, including stores outside the result's dependency chain, register aliases, partial writes, live flags and clobbers. Require a reason before ignoring an operation. Keep the supported instruction subset small. Avoid building a general x86 semantics or intermediate language.

## 30.3 — Cases, exposure and budgets

Use the odd packed byte and dword loops from the [29 fixed builds](experiments/29-portable-verification/compact/data/manifest.json) and the known AD1 adaptation for a public pilot. Calibrate one success, one unsupported valid case and one faulty case. Freeze the obligations, tools, trust assumptions, budgets, release order, treatment of timeouts and audit rules before evaluating either route.

Build a manifest from the [nine earlier independent discoveries](experiments/29-portable-verification/compact/data/external.json.gz) and the [29 search archive](experiments/29-portable-verification/search/data/reserve.json.gz). The [46 packed links](experiments/29-portable-verification/compact/data/reserve_rows.csv) comprise 23 distinct binaries at one placement and their 23 relinked counterparts. Several share an author, starting source or loop. Use both placements for revalidation and count them once. Keep continuations, compiler variants and near-identical loops together. Document shared ancestry across experiments.

* Split by author lineage into disjoint development, repair and final sets. The public pilot and its derivatives stay in development. Aim for at least six unseen lineages in the final set, including Rust, hand IR and assembly, both table widths, different unroll factors, pointer and indexed traversal, blend and mask sums. Hold back at least one combination of familiar operations. Publish any shortfall before scoring.
* Select one representative per lineage by seeded draw from eligible originals before trying the checkers. Balance the split by implementation strategy. Use other builds for within-lineage transfer. Freeze ambiguous cases and exclusions with reasons. A missing symbol size, unfamiliar instruction or failure to locate a loop is a result.
* Give fresh authors isolated packets. Keep other routes, historical timings, reserve sources, disassembly and fault cases outside the packets. These are existing public archives. Report actual exposure and label previously inspected cases as such. If a genuinely unseen set is too small, commission a few independent workers against the same ABI and tables before checker development.

Run three matched pairs of independent checker authors. Start with a pilot budget of 10 active minutes for construction and three successive 3-minute repair windows per route. Adjust once after the pilot if needed. Rotate the repair order across pairs. Both routes in a pair receive the same releases and access to diagnostics. At each checkpoint freeze the checker, its rules and any per-worker inputs. Forbid edits to the workers or relinking to simplify verification. Retain each route's own work across windows. Count inspection, generation, failed attempts, debugging and checking within the budget.

At each release, score the next cases before revealing them for repair. Then measure recovery and regressions on earlier cases. Archive every checkpoint. After the last freeze, evaluate **all checkpoints** on the untouched final set without returning feedback. This gives a cost curve on a constant denominator. Keep any subsequent rescue separate.

## 30.4 — How much assurance did we buy?

The independent evaluator reconstructs the linked bytes and loaded constants, checks the nominated region and assumptions, and reviews each claimed argument against the frozen obligations. Review each distinct instruction rule or template once against its stated semantics, then check each use, including its preconditions, against the decoded operands. Reject an acceptance that rests on a missing effect or an unjustified premise even if the worker happens to be correct. Trace a selection of concrete states through the region and compare with the independent specification. Run the existing caller, protected buffers, ABI and guarded-stack tests on the whole function. Retain counterexamples. Passing these tests alone cannot qualify a correspondence argument.

Use independent valid variations and deliberately incorrect builds. Hold back fault locations and include edits outside the obvious instruction pattern. Pair each modified binary with its original. Report how many faults the checker distinguishes on originals it actually covers. Refusing both gives no evidence of discrimination.

| Control | Expected interpretation |
| --- | --- |
| Rename registers, interleave independent groups, change placement or an unused table lane | Valid variation. Measure lost coverage and repair cost |
| Correct table with swapped mask bits, wrong stride, wrong widening or mixed halves | The table theorem can survive while local correspondence fails |
| Use the previous group's count, duplicate a summand, lose a high half or clobber a live register | The local state transition fails |
| Add an out-of-range temporary store, change the back-edge bound or overwrite a needed flag | A correct-looking value computation is insufficient |
| Stale evidence, wrong address, shortened region or a sidecar omitting a store | Refuse the binding or recover and check the real region |
| Incorrect initial cursor, final reduction or scalar remainder outside the region | The local claim may hold. The broader claim or whole-call test must expose the error |

Verify that each fault survived lowering and has a reachable witness or independent argument for the broken claim. Retain equivalent mutations separately. Classify each outcome as established under listed assumptions, contradicted with evidence, or unknown. Unsupported code and timeouts are unknown. Report invalid acceptances, valid cases wrongly contradicted and valid cases left open separately. A confirmed false acceptance disqualifies that checker version from the trusted comparison. Preserve its raw coverage and charge repair and clean revalidation. Zero observed escapes gives limited evidence about the checker.

On one Rust and one independently written assembly case selected before scoring, allow each route a further five minutes per worker after the last freeze to discharge the surrounding assumptions. If the local claim is still open, record that and charge any remaining local work first. Follow the ABI entry through initialisation and loop guards, then the exit through horizontal reduction, short inputs, scalar cleanup and return. Record the extra obligations and elapsed effort even if the attempt stops early. This tests whether a cheap local argument leaves most of the work elsewhere.

Distinguish Lean proofs, trusted instruction rules, mechanically replayed facts, manual judgments, samples and outstanding obligations. Bind the checker version, premises, sidecar, proof dependencies, source, toolchain, flags, object, linked bytes and constants. Replaying a trusted checker is weaker than independently proving its instruction semantics.

## 30.5 — Scoring and decisions

For each matched pair and checkpoint report the following.

* **Coverage against cost.** Count audited representative loops established at both placements, with and without hints. Show first-pass coverage, additional cases per repair, time to first success, cumulative time to common coverage levels and remaining unknowns. Leave unreached levels visible. Break down failures by location, state mapping, instruction interpretation, memory effects, composition, control flow and audit.
* **Where the time went.** Separate author effort, sidecar work, audit, clean checking, cached replay, relinking and machine CPU. Record inference usage where available. Use cumulative active author seconds plus required hint preparation and independent review time as the primary cost. Include route-specific preparation, failed attempts and waiting inside sessions. Report automated replay outside sessions separately. Price each checkpoint as a delivery, charging shared rules once per sequence and keeping the extra research audits of superseded versions separate. Show common setup once and the marginal cost of each additional worker. Report total effort across the observed sequence without projecting future payback.
* **Practical effect.** Replay the frozen 50- and 105-second packed compaction nominations from the [29 search](experiments/29-portable-verification/search/data/curves.csv). At each deadline compare the lowest worst-class time ratio among covered nominations with the lowest among all tested packed nominations. Reuse timings only on matching binary identities. Separate previously exposed workers from the held-out subset. Require both placements and the original common checks. Keep the original denominator and separate the stronger local requirement from full-function coverage. Report no qualifying choice explicitly. This retrospective comparison measures the opportunities excluded by the checker. It does not predict how agents would search with live feedback.

Retain the registration, split and ancestry, packets, checker revisions, sidecars, exact claims, traces, fault witnesses, audit decisions, costs and reproduction commands under `experiments/30-machine-code-correspondence/`. Report all pairs and exceptions. Avoid pooling related binaries or successive checkpoints as independent replications.

Prefer templates if they achieve comparable audited coverage more cheaply. Prefer data-flow checking if it recovers its construction cost on unseen lineages or admits consequential implementations the templates miss. If locating the loop dominates, test a minimal producer-supplied record next. If entry and exit dominate, prioritise the interface between the loop and its caller. If neither route is dependable, identify the smallest unsupported operation or trust assumption that prevented a useful result.
