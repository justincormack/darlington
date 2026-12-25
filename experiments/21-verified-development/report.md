# Experiment 21 — Direct verification versus verified derivation

[Plan](../../experiment-21-verified-development.md)

## 21.1a — Calibrate full development and maintenance

**Aim.** Exercise four workflows on a [different data structure](pilot/Spec.lean)
before setting queue budgets. Each pilot implemented a stack, then a
fresh continuation adapted that developer's file to pop up to n entries.
The contract describes only the final contents. The first release
removes at most one entry per request. All eight turns used the
[common instructions](prompt.txt) and a 150 s ceiling.

**Results.** All eight proved their contracts under the [external
checker](Check.in). First verified stack snapshots took 21.8–37.9 s.
The two workflows requiring references saved checked reference drafts
after 12.4 and 13.1 s. The batch updates passed in 19.2–39.7 s and
used array truncation. All four forecasts anticipated reusing the
reversed array invariant. Two forecasts and edits landed in the same
poll. Separate commands will make their ordering easier to observe.

**Decision.** Keep a batch branch for the queue with a separate score.
Allow 180 s per queue delivery, including forecast and local checks.
The main tasks add circular addressing, per-operation replies, final
contents, several physical stores and proof obligations on arbitrary
traces. Keep four blocks. No pilot outcome enters the main comparison.

## 21.1b — Can both axes change independently?

**Aim.** Verify each realisation before assigning work, determine
whether the study can distinguish bad changes and establish runtime
controls. The [list relation](tickets/Old.lean) describes observable
replies and the final FIFO. The [revision](tickets/New.lean) replaces
the oldest item on full at positive capacity. The [control](control.py)
uses a store law and an address law. The same queue proof template
covers a flat array, two blocks with an odd tail, and masked indexing
with general fallback. The full-queue case uses the existing pop and
push arguments and a new address equality.

**Results and decision.** All six contracts and the grouped control
checked. Negative controls rejected gaps, weakened claims, extra
axioms, stale full behaviour and invalid eligibility. The separate
[mask trace](data/validation.json) used the helper only at the six
tested positive powers of two. All seven compiled controls matched
the Python oracle. Freeze the [rules](protocol.md) and
[assignments](data/freeze.json). Keep control code, the evaluation
workloads and future changes outside the session directories.

## 21.2 — Price the first verified delivery

**Aim.** Measure development from a common relational contract. A
builds directly. B verifies a reference before independently building
an efficient implementation. C uses verified derivation, choosing
which steps to retain. D is free to choose. The prompt requires B
and C to compose a reference theorem and an equivalence. Beyond
that, agents design their own abstractions. No one sees the controls.

**Results.** Each of the 16 initial histories produced a passing
proof and a checked final source. The table gives arithmetic means
in seconds from launch over four histories per arm. The reference
column uses the first separately checked reference. Executable is
the first observed compiling file with the target definition.
Verified includes the external theorem check on the captured source,
timed at capture. Turn includes later changes and local training.

| Workflow | Reference | Executable | Verified | Turn |
|---|---:|---:|---:|---:|
| A · direct | — | 30.6 | 76.7 | 128.0 |
| B · reference | 16.2 | 36.5 | 73.6 | 131.2 |
| C · derivation | 17.6 | 46.0 | 97.1 | 154.9 |
| D · free | — | 29.7 | 76.1 | 146.1 |

All D submissions proved the contract directly. B and C both used
their checked reference and bridge. Their implementations converged
on a list model and a concrete array simulation. Some wrote separate
lemmas for the live prefix and queue transitions. None initially
proved a queue theorem parametric in an arbitrary store, as the
evaluator did. The four histories per arm are small samples of
workflows with substantial overlap.

**Decision.** Follow every branch. C starts 20.4 s behind A to first
verification. B has already absorbed its reference work in the
mean time to that gate. The separate reference intervals are measured
work, not the marginal effect of supplying a reference. Initial
implementation, invariant design and proof often overlap. The
interval after the first executable includes other work and cannot
be attributed wholly to proof discovery.
