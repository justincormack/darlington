# Experiment 20 — Do intermediate representations help verification?

[Protocol](../../experiment-20-intermediate-representations.md)

## 20.1a — Calibrate proof work

**Aim.** Find a budget that allows several rounds of proof development
and check that the monitor can recover earlier drafts. Six independent
endpoint-only [pilot sessions](data/runs/) had 150 seconds each. The
first three solved [fusion](fusion/Task.lean) or a
[running sum](prefix/Task.lean) in one observed draft. The fusion
agent reduced the array to a list and used induction. Both prefix
agents independently generalised over the accumulator and output.

**Follow-up.** These turns took just 16–21 s. Add three sessions
on [array rotation](shift/Task.lean), which requires reasoning about
a changing buffer. All three used an indexed invariant, revised
their proofs and finished in 41–42 s.

**Decision.** Allow 120 s per main turn, roughly three times a rotation
turn for the more involved representation obligations. Run the four
planned blocks, keeping all pilots out of the comparison.
