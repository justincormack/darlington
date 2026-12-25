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
