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

## 20.1b — Check the tasks and grader

**Aim.** Give each problem a public contract, an executable alternative
and a genuine last step left to the maintainer. Use the pinned Std
library in all sessions. [Prepare](prepare.py) extracts the catalogue
from the checked theorem headers. The intermediate modules use
structural recursion with no additional termination lemmas, custom
tactics, global simplification rules or axioms.

| Task | Supplied intermediate step | Still to prove | Common automation |
|---|---|---|---|
| [Compaction](compact/Task.lean) | [Write into a separate destination](compact/Steps.lean) | Writing behind the reader preserves unread input | [1 of 4](data/compact-checks.json) |
| [Packed symmetric difference](bits/Task.lean) | [Fuse words in Nat](bits/Steps.lean) | Connect word shifts, masked offsets, truncation and the low bit to membership | [2 of 3](data/bits-checks.json) |
| [Ring queue](ring/Task.lean) | [Move from a list to functional memory](ring/Steps.lean) | Show that array indexing and updates implement this memory | [0 of 4](data/ring-checks.json) |

**Results.** After introductions and simplification with the relevant
definitions, grind closed fresh_spec, project_bit and project_xor.
None of the three final contracts closed. These are small probes of
default automation. The hidden controls proved all contracts. The
[grader](grade.py) rejected a changed target, weakened theorem, gap
and extra axiom in each task. Replay of the six pilot sessions found
one already passing first rotation draft and two that needed repair.

The [native checks](data/benchmark.json) passed 511 compaction cases,
32,175 packed queries (including indices beyond 64 bits) and 24,576
queue traces. The [benchmark](bench.py) builds one binary per problem
with Lean and leanc -O3. After one warm-up use nine shuffled pairs on
CPU 4, including process startup, input generation and checksum.

| Workload | Median target / reference time |
|---|---:|
| 150 arrays of 20,000 values, about 3/7 retained | 1.106 |
| One million queries over 256-word sets | 0.216 |
| 60 traces of 1,024 queue operations at capacity 128 | 0.234 |

**Decision.** Keep compaction as a negative performance case. Its
explicit cursors cost more than fresh filtering on this workload.
The other two candidates show useful savings. These short checks
establish context for proof tasks, with no allocation guarantee or
claim about other workloads. Each condition gets the identical target.

## 20.2 — Observe the independent sessions

**Aim.** Compare a common target (A), intermediate code (B), code and
plain-text claims (C) and those materials plus importable proofs (D).
See the [frozen rules](protocol.md) and [assignment](data/freeze.json).
Each block contributes one observation per cell.

**Block 1.** All twelve reached a checked proof. The first passing
ring proofs took 37.9, 37.3, 38.7 and 24.9 s in A–D order. The first
three connected array slots directly to the list. D proved a memory
correspondence and used model_spec. D also used copy_spec on
compaction, while the packed query session went directly to
Nat.testBit without inspecting the extra material. Continue unchanged
to test whether these choices recur.

**Block 2.** All twelve passed again. D reused the queue simulation
and finished that proof in 23.2 s against 31.0–37.5 s in A–C. The
other two D sessions took different routes from block 1. Compaction
used only written, a single update lemma. Packed queries reused
fused_spec. Session s24 produced a passing draft, broke it and
restored it. Keep first-pass and final acceptance separate.

**Block 3.** All twelve succeeded. The D queue submission reached a
passing draft in 25.2 s with model_spec, repeating the first two
blocks. The D compaction proof again used written alone. The D
packed query session displayed Proofs.lean and chose a direct
argument. Two passing query drafts failed on a later edit before
recovering. Reviewing snapshots is already useful for separating
initial proof discovery from subsequent changes. Retain the planned
fourth block without escalating difficulty.

**Block 4.** Every submission passed, with D queue time at 18.9 s.
Compaction used copy_fresh to relate a separate destination to the
fresh array. The D packed query session took 36.5 s without displaying
or depending on the extra material. End the study here as planned.
After scoring, release the feasibility proofs for
[compaction](compact/Control.lean), [packed sets](bits/Control.lean)
and [the ring](ring/Control.lean).
