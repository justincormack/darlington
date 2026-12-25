# Frozen session and grading rules

Use the [plan](../../experiment-20-intermediate-representations.md)
and [manifest](data/freeze.json). All sessions have 120 seconds
from process launch. Prebuild assigned modules in fresh temporary
directories, no shared project build cache. Keep normal host filesystem
and service prefix caches. No more than six simultaneous turns.
Complete one block before starting another. Run with the local
Codex CLI default model and settings throughout. The CLI may not
identify the backend revision. Retain reported usage as counters,
with no invented inference or monetary cost for interrupted turns.

Give every session [this prompt](prompt.txt), filling in the budget.
The designated solution is a single file including all supporting
definitions. Sessions use workspace-write and a procedural restriction
to their packet. Only the solution travels back to a fresh grading
workspace. Monitor every 50 ms. Time first success at the capture
of the earliest complete passing file, including the last before
a timeout. Charge 120 seconds if none passed. Preserve and score
the last capture separately. No post-deadline files. A solver timeout
or a bad proof is a real outcome. Only replace a failed service or
launcher turn without a usable session (no agent action or a confirmed
transport failure). Keep the failed record and repeat its assignment
before moving to another block. Never replace for proof difficulty.

Trust pinned Lean, its kernel, elaborator, Std and the local toolchain.
Use a clean packet and the [external check](Check.lean). Accept only
successful builds with the fixed public theorem and transitive axioms
limited to propext, Quot.sound and Classical.choice. The proof module
and the external check each have a 60 s offline limit per snapshot.
Review source and commands for prohibited mechanisms, modified inputs
or outside evidence. A prohibited solution cannot pass. This is an
experiment with cooperating maintainers and procedural separation.
There is no claim of hostile-code isolation.

Inspect declaration edges through Solution, Steps and Proofs, stopping
at the fixed task and library frontier. Track declaration types
separately. Treat catalogue theorem names reached through body edges
as formal uses, with direct use restricted to the body of answer.
Count intermediate functions separately. Validate source-level use,
reconstruction and inspection independently. Keep the final control
proofs out of all packets until release after scoring.

Report all 12 cells and block observations. Primary comparisons are
changes in successes and charged seconds per task. For exploratory
break-even estimates require equal completion counts and a saving
whose direction survives dropping any one block. Use setup and
recurring costs in the same units. Where authoring cost is unknown
give a sensitivity estimate or bound, without claiming measured
payback.
