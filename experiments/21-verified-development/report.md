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
