# 35.5 · What survived change?

**Aim.** Compare the same deliveries at a common, linked check boundary and see whether proving candidates changes the search. This is one paired history with two replicated checkpoints. [Registration](../scored.md) · [Calibration](protocol.md) · [Baseline](baseline.md) · [Review](evolution-review.md)

## Cost and benefit

The table charges from a maintainer's recorded start through a frozen submission, including failed attempts and local checking. The chart uses independent confirmation to decide eligibility at those submission times. It gives no credit for later repairs of discarded alternatives. T and the checked selections coincide at each deadline. M is the common model. There is no A1 series after the pilot.

| Completed packet | Rust marginal s | Assembly marginal s | Rust cumulative s | Assembly cumulative s |
|---|---:|---:|---:|---:|
| [Library](task.md) | 44.67 | 34.14 | 44.67 | 34.14 |
| [Profile](search.md) | 79.61 | 91.50 | 124.28 | 125.64 |
| [Shift](shifted.md) | 34.68 | 13.63 | 158.96 | 139.27 |
| [Multiply-add and client](change.md) | 101.33 | 56.02 | 260.30 | 195.29 |
| [Layout trial](layout.md) | 37.12 | 22.89 | 297.42 | 218.17 |
| [Alias caller](alias.md) | 37.63 | 36.77 | 335.05 | 254.94 |

![Cumulative deliveries and held-out client times at both placements](history.png)

At 60 s both had a usable library, at 150 s only assembly had finished the workload review, at 240 s only assembly had the additional operation and layout trial, at 300 s only assembly had the new caller and by 360 s both were complete. At every deadline with a library, the original client remained within 5% of original Rust. These are marginal submission costs conditional on shared infrastructure and subsequent review. They exclude the independent evaluator's setup, rechecks and reserve timing. [Calculation](compare.py) uses the explicit first read in [B's multiply-add log](B/continuous/madd.log), 10.3 s before the start file. Other timers are self-recorded proxies. Launch, reading and handoff delays can differ by seconds. Treat the difference of 80 s as descriptive.

[Reserve results relative to original Rust](bench/evolution-0.md) and [relative to assembly](bench/evolution-1.md) include every submitted version on both mixes. IDs 0–1 are the original implementations, 2–3 the retained shared steps, 4–5 the layout trials, 6–7 the final callers and 8–9 their independent repeats. Even the last Rust and assembly versions have exactly their original poly bodies. At +0 the final Rust and assembly workers take 2.902 and 2.905 ns per complete initial request, 2.643 and 2.563 ns shifted. At +32 the corresponding times are 2.898 and 2.902, 2.640 and 2.565 ns. The two instructions saved in assembly are visible in the counters. The scalar workers use no heap, and the final leaves use no private stack. The common client uses 32 bytes including its internal return slot. We measured polynomial throughput, not the latency of the newly added in-place call.

## Search and verification

Six fresh sessions received only their own starting point, API, [search packet](search.md) and executable tools. Two candidates maximum, 180 s per session. The two continuous arms continued to the shift, operation and layout packets. Repetitions used continuous checking. Fresh sessions received only their own accepted operation checkpoint for the alias task. Isolation and timers were procedural. Runs overlapped, with training pinned separately. We interleaved the arm order within available slots. No future tasks, reserve scores or other submissions were supplied. No worker saw the shared Lean file. This part measures the cost of using a common verification service.

| Session | Seconds | Initial reserve ratios +0 / +32 for alternatives 1, 2 | Worker checks during search |
|---|---:|---|---|
| [Rust continuous](A/continuous/log) | 79.61 | .981 / 1.086 · .967 / .999 | both unresolved |
| [Rust deferred](A/deferred/log) | 55.67 | 1.001 / 1.000 · .945 / 1.121 | first passed, second unattempted |
| [Rust repeat](A/repeat/log) | 55.90 | .999 / 1.034 · 1.077 / 1.108 | both unresolved |
| [Assembly continuous](B/continuous/log) | 91.50 | 1.071 / 1.000 · 1.001 / 1.001 | second passed |
| [Assembly deferred](B/deferred/log) | 64.94 | .999 / .965 · 1.017 / 1.016 | first passed, second unattempted |
| [Assembly repeat](B/repeat/log) | 73.19 | .999 / 1.001 · .997 / .964 | second passed |

All 12 passed native tests. Each session chose its starting code on training. At 60 s the Rust repeat and deferred sessions were finished, at 90 s all except continuous assembly and at 120 s all six. No first material improvement was observed, tested or verified. Both policies exhausted the two-candidate allowance well before their deadline. Deferred verification saved some observed effort but we cannot tell how it would change discovery with a larger search. Some logs captured a shell pipeline's final command status. Use the saved per-symbol verdicts and the independent audit. A successful exit line alone is insufficient.

* **Strategies.** Common-case shortcuts guarded x=0/1 and used masks or conditional moves. The assembly workers also tried changing the cross-term schedule and computing the square independently. The agents cited unpredictable branches and register pressure. The Rust deferred worker's first change compiled away. A shortcut that looked attractive at one address became slower at the other even on holdout. [Rust ratios](bench/search-0.md) and [assembly ratios](bench/search-1.md) include the unselected code. Keep placement in the decision.
* **Shift.** All proof obligations survived the change from 75% to 12.5% small cases. Assembly [declined further changes](B/continuous/shift.log). Rust [tried earlier carry propagation](A/continuous/shift.log), gaining about 3% shifted with no initial benefit. Guarded shortcuts could regress. Assembly deferred candidate two cost 6.8% and 7.0% more on the shifted reserve. No decision changed.
* **Operation and client.** Both maintainers shared an inlined multiply-add, Rust through a [private function](A/continuous/madd.rs), assembly through a [macro](B/continuous/madd.S). No temporary array was needed. The symbol adds a six-word read contract. The polynomial arithmetic and caller remain unchanged. Moving the cross term later in assembly did not give a reliable win. [Rust](A/continuous/madd.log) spent 27.82 s inside ten checker invocations and 4.04 s on native runs including builds. [Assembly](B/continuous/madd.log) spent about 3.74 and 1.76 s in four of each. Thus direct checker time explains about 24 s of the 45 s difference here. Additional attempts, including swapping operands which emitted identical vmadd, also cost time. One cannot assign the entire difference to the checker.
* **Representation.** [Rust](A/continuous/layout.log) predicted conversion elimination correctly. The new high-first struct and field assertions produced identical executable hashes to multiply-add at both placements. [Assembly](B/continuous/layout.log) actually swapped the accumulator and restored it with six extra moves, increasing poly from 72 to 90 bytes. Shifted cost rose about 3%. This tests a private round trip at one boundary. It gives little evidence about retaining a different storage format across many operations. High.roundtrip and the arithmetic laws survived. Only final effects are checked automatically at machine level. Intermediate field roles were inspected manually.
* **Caller.** The original Rust shared reference and value return cannot alone implement output overlapping the first operand. Both [Rust](A/caller/log) and [assembly](B/caller/log) added a leaf taking snapshots before writes. The [Rust repeat](A/replica/log) took 38.71 s, the [assembly repeat](B/replica/log) 32.08. All four passed first try. The two Rust versions emitted identical 88-byte functions. Assembly used 74 and 76 bytes. Lean's prebuilt addInto_spec and alias_spec survived. New obligations were memory permissions, live output prefix and store-free failure at arbitrary capacity. The original caller remains disjoint. Rust uses raw pointers, with explicit validity, alignment and exclusivity assumptions. One input is const-qualified at source, identical at the SysV boundary. No A1 proof of unsafe Rust is claimed.

## Proof repair and decision

An independent check of the original 12 candidates on both exact reserve layouts including the adapter left seven candidate bodies unresolved with whole-width addition. [Original audit](evidence/search.jsonl) · [Explicit carry](evidence/search-carry.jsonl). The driver matched operands of each multiplication against the expected Horner products. A timeout could look like a failure to match. A repeated check of the same Rust vmadd either passed at about 1.4 seconds or exceeded 1.5. This frustrated the expectation that reordering a sum was a cheap replay.

We replaced 128-bit addition **in the checker** by low-word addition plus the unsigned carry into the sum of the high words. The [shared model](model.md) already had this decomposition. This recovered six of the seven missing cases on unchanged bytes. Total wall inside 28 poly checks fell from 45.73 to 14.89 s, counting refusals. On the final campaign vmadd median check time was 0.067 s including setup. This was an evaluator intervention, after search and before the alias packet. The original choices stand.

The remaining [assembly body](B/continuous/one.S) starts with x². The existing product list could never justify it. [Expanded.lean](Expanded.lean) proves an alternative factorisation using the same multiply-add theorem, and [the additional check](evidence/expanded) matches the new operands, sharing the two identical cross products of the square. Both original placements passed. That code was slower on the changed workload. This repair bought evidence, with no lost speed recovered. Keep an algebraic alternative when the implementation actually changes the algorithm.

[Final audit](evidence/evolution.jsonl) contains all 274 routine checks on 34 links, including disjoint and exact-alias paths in each add_into record. All passed. The [separate alias run](evidence/aliases) checked a fresh seed, 31,360 calls per implementation, and required matching add_into bytes in both benchmark executables. The first reader for each arm anticipated the frame repair. The greatest surprise was proof search instability inside equivalent arithmetic. Pursue simpler external checking before a new low-level representation.
