# Experiment 22 — The economics of verified optimisation search

[Plan](../../experiment-22-verified-optimisation-search.md) · [Reproduction](reproduce.md)

## 22.1a — Establish the contracts and timing references

**Aim.** Check that the same external gate accepts ordinary Lean
implementations and catches invalid changes before any search begins.

**Results.** Both baselines checked under the pinned Lean toolchain.
The [compaction contract](compact/Spec.lean) observes both the ordered
sequence and the sum in UInt32, including overflow. The [baseline](compact/Baseline.lean)
filters into a fresh array and reduces it separately. The [queue contract](fifo/Spec.lean)
is byte-identical to Experiment 21's reject-on-full FIFO. The private
timing reference is that study's 1Aflat draft 5, a specialised array
worker with bounded wraparound and reversed replies.

In [11 negative controls](data/controls.json), changing order, dropping
the last input, perturbing the sum, using a mask without establishing
eligibility or accepting a full push broke the supplied proof. For
each case study, the external check also rejected a weaker theorem,
a proof gap and an extra axiom. This tests the gate on known fixtures.
The proof establishes the source contract. It does not establish the
compiler's correctness or make unreviewed submissions safe to execute.

**Decision.** Retain these two references and measure native candidates
against them. Keep the evaluator's code and proofs outside future search
packets. The pilot will explore performance variation before asking
agents to spend time verifying a search space.

## 22.1b — How much useful variation do the first families produce?

**Aim.** Test whether ordinary source changes yield distinct native
workers, change performance and interact with workload properties.
These are private calibration runs. Only the two references have
external proofs. No scored searches have seen these results.

[Compaction](generate.py) varied pushing to a reserved array, setting
slots in a fresh array and reusing the input. The last two allowed
writing every element at the output cursor or writing only on a
match. Each strategy crossed unroll factors 1, 2 and 4 with reduction
after filtering, fusion with one sum or fusion with two sums for
widths above one. The queue crossed flat or blocked storage with three
indexing and three reply strategies.

**Results.** All 60 binaries passed the independent Python checksum
checks, including 144 short compaction cases or 2,304 queue traces
per applicable binary. The ten pilot seeds also matched. Each
alternative had a distinct [linked code fingerprint](data/workers.json)
within its case. In the [paired results](data/summary.csv), lower
ratios are better. The reference is 1.0 in each class.

| Case | Alternatives | Best aggregate ratio | Worst | Best generated setting |
| --- | ---: | ---: | ---: | --- |
| Compaction | 40 | 1.267 | 3.655 | Reserved push, width 4, separate reduction |
| Queue | 18 | 1.044 | 1.856 | Flat, modulo, reversed replies |

The aggregate hides real interactions. On sparse long inputs, width
one with a separate reduction cost 1.64 times baseline with unique
storage reuse versus 2.61 with a fresh fixed-size store. With a
retained snapshot those ratios were 6.59 and 6.01. For flat queues
using bounded wraparound, an array of replies beat a reversed list
on bursts (0.89 versus 1.04) and lost on the first class (1.50
versus 1.02). Close rankings remain uncertain.

The first sweep cost 15.2 elapsed seconds to build with four jobs.
Summed command times were 13.0 s for solution elaboration and C
generation, 14.0 s for harness generation and 30.9 s for native
compilation and linking. The measurement script took 21.0 s
including input checks and process overhead. Sibling CPU 12 recorded
3 busy ticks in 1,754 during paired runs.

**Decision.** No generated point improved aggregate performance
over its reference. Keep the queue as a small comparison. Before
freezing the primary case, try the library traversal. The generated
baseline C uses a machine-sized index and `lean_array_uget_borrowed`.
The width-four push worker uses `lean_array_get_borrowed` with
natural-number indices. This observation suggests an experiment,
without isolating the cause of the difference.
