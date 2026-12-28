# Experiment 35 · Evolving verified low-level implementations

28 December 2026 · [Plan](../../experiment-35-verified-low-level-evolution.md) · [Initial budgets](registration.md) · [Scored protocol](scored.md) · [Reproduction and costs](replay.md)

**Assembly remained maintainable through this small sequence, with no material end-to-end performance advantage.** The main practical improvement came from changing the verifier. Exposing one carry explicitly recovered six of seven failed polynomial checks on the same machine code. A different factorisation needed a different mathematical argument. Both repairs worked without changing the programming language.

The other question concerned retaining semantic structure. Supplying a complete refinement cut recovery of the starting theorem from 41.8 s to 7.8 s. After recovery, the next two edits took 44.3 s with that model and 35.0 s with just helper contracts. A head start and a recurring saving are different outcomes. These observations do not establish payback for building the complete model.

## 35.1–2 · Can we check actual implementation changes?

The [pilot](pilot/assurance.md) adds two unsigned integers with logical lengths zero through three and zero-padded physical inputs. The sum is exact, may occupy four words, and must fit the output capacity. A real caller uses two separately linked helpers, first adding with carry and then normalising. It returns on every admissible request, including both specified errors. Each of the four builds passed 4,788 native oracle cases, with separate guard and ABI probes. The checks rejected all six linked mutations with fresh identities, including a bad call target and a preserved-register clobber.

| Route | What passed before and after an instruction-changing edit | Boundary and decision |
|---|---|---|
| [A1 · Rust](rust/report.md) | Lean checked the translated addition, length and caller including status and ordered writes | Trusted extraction of optimised MIR emitted with the object. Trust rustc up to MIR and the narrow reader. No physical calling-convention or byte guarantee from A1. Stop here for source checking. |
| [A2 · compiled Rust](machine/report.md) | Same build, symbolic execution of linked functions including actual stack, calls and return. Entry leaves fell from 25 to 7 after changing the length algorithm. | Carry forward the machine route. The linked check added physical obligations and exposed compiler choices. It cannot prove Rust borrow validity or general compiler correctness. |
| [B · assembly](pilot/review.md) | Same machine method, 33 entry leaves before and after changing how carry becomes a word | Passed the gate to study proof maintenance. Both leaf and composed arguments survived the edit. |

[Aeneas and Charon requirements](rust/report.md) differed from the installed pins. We used a small auditable translation under explicit trust. [Doppio and Kraken](machine/report.md) supplied independent Lean decoding checks. We used [Triton](tools.md) for instruction semantics and bit-vector solving. The mathematical theorems are kernel checked. The connection between their definitions and the solver formulas is a **manually reviewed bridge**. Trust the decoder and execution tools, solver, path driver, loader and declared CPU and memory assumptions. A1 and A2 share their starting build. They supply complementary evidence, without a proof of the compiler. The [assurance matrix](pilot/assurance.md) records coverage by obligation.

## 35.3 · Which evidence helped the next maintainer?

Three fresh sessions received the same edits and theorem. The application evidence varied. Each had executable terms defining what to prove, the same underlying machine service and its own dependency closure. See the [matched study](retention/report.md) for the packets, attempts and open task.

| Supplied evidence | Recover s | Carry edit s | Normalisation edit s | Cumulative fixed work s |
|---|---:|---:|---:|---:|
| B1 · public facts | 41.78 | 14.27 | 20.61 | 76.66 |
| B2 · also helper contracts | 18.48 | 14.36 | 20.68 | 53.52 |
| B3 · also complete refinement | 7.76 | 13.32 | 30.95 | 52.04 |

All three reused their own preceding theorem. All anticipated local repairs. Simplifying a Boolean length expression cost B3 extra attempts. The helper and top-level layers were built together in about three agent-minutes. Their separate construction prices are unknown. Even the largest saving here did not recover that combined cost. No open-task candidate met the two-placement speed criterion. Keep the helper contracts for the larger study and measure the machine argument separately.

## 35.4–5 · What could the two arms deliver?

We calibrated down to a [two-word library](library/baseline.md) with logical length, comparison, addition, subtraction, multiplication and a polynomial client. Arithmetic is modulo 2^128, including underflow. Only the final normalised result encounters the capacity check. The native client always takes three coefficients. [Lean](library/model.md) treats arbitrary lists. The pilot and library have different arithmetic contracts. The experiment does not cover a variable-trip multiprecision loop.

Both implementations delivered the library, reviewed a workload shift, shared multiply-add across the client, tried a high-first intermediate and added a caller that can overwrite the first operand. We combined operation and client work in one packet. The first improvement and final caller repair were replicated. The linked machine argument covers both arms under the same trust assumptions. The common adapter uses SSE2 for a two-word store, beyond the independent Lean decoder's coverage here. Its six paths were checked with the trusted machine route. [Baseline review](library/review.md) · [Incremental review](library/evolution-review.md) · [Results and proof changes](library/evolution.md)

![Delivery cost and client time at cumulative deadlines](library/history.png)

* **Work.** In this single paired history assembly took about 255 maintainer-seconds and Rust 335, conditional on the same supplied infrastructure. Of the 80 s difference, 45 came from the multiply-add round. Rust spent about 24 more seconds in checker calls there. An extra Rust adaptation on the workload shift also cost time. On the replicated alias repair all four submissions passed first try in 32–39 s. This is weak evidence for a language ranking.
* **Speed.** The final assembly polynomial alone took about 1.22 ns against 1.52 ns for Rust. Including the caller, both were about 2.90 ns initially. With more full-width requests, assembly took about 2.56 ns against 2.64 ns. Both placements stayed inside the 5% margin. A single placement would have credited a Rust shortcut with a 5.5% improvement while missing a 12.1% regression at the other. No demonstrated gain required explicit control of instructions.
* **Search.** Six sessions tried 12 candidates. Continuous and deferred sessions selected the starting code. The two-attempt limit bound exploration before the clock did. All passed native tests. The original common audit left seven alternatives unproved. The [revised arithmetic check](library/check.py) and [expanded algorithm theorem](library/Expanded.lean) eventually closed all seven. These later repairs earn no retroactive search credit. No material tested improvement was lost to proof failure.
* **Locality.** The high-first conversions disappeared in Rust and survived as six extra moves in assembly. In-place output required new alias, frame and error checks. Existing arithmetic lemmas survived. Rechecking every linked routine was cheap here. Predicting the difficulty of proving equivalent operand expressions was harder than predicting which mathematical theorem changed.

## 35.6 · Is a typed mechanism justified?

The [gate](scored.md) required two independently caused repairs costing at least 30 agent-seconds each which one construction check could plausibly prevent. It did not open.

| Exposure | Observed failure or near miss | Decision |
|---|---|---|
| Register preservation, bounds, carry, target and errors | Six pilot and four library fault injections failed as intended. No corresponding repeated spontaneous bug among delivered versions. | Keep the fault tests. Injections cannot establish a repair rate. |
| Representation and aliasing | Two layout trials and four caller submissions preserved semantics. The Rust boundary required explicit pointer conditions. | Retain test and frame contracts. No repeated repair cost. |
| Instruction coverage | The adapter's first SSE2 move defeated independent Lean decoding in both arms. | One shared tool limitation. A type for worker buffers would not fix it. |
| Nonlinear arithmetic | Direct composition timed out. Whole-width addition made operand matching unstable across several implementations. | Improve external checking first. Explicit low carry reduced the aggregate time for 28 polynomial checks from 45.73 to 14.89 s and left only the expanded algorithm. |
| Changed algorithm | Squaring x first invalidated the list of expected products. | Add the scoped factorisation lemma and change the matching equations. One occurrence, with no speed benefit. |

**Next experiment.** Keep x86 and introduce one real variable-trip carry loop with a pointer advance and a tail. Give independent maintainers the same arithmetic facts. Compare a supplied loop invariant against a supplied invariant plus a mapping from registers and addresses to its state. Change traversal or unrolling after the first proof. Charge the mapping's construction and test whether the first edit recovers it. This targets the largest untested step between these bounded paths and a reusable arithmetic library. A second target or a typed low-level language can wait for evidence from that test.
