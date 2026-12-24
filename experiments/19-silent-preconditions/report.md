# Experiment 19 — When a caller quietly stops supplying a guarantee

[Plan](../../experiment-19-silent-preconditions.md)

## 19.1 — Calibrate away from the main tickets

**Aim.** Check whether fresh maintainers can integrate a producer
change and distinguish a broken guarantee from a preserved one in
110 seconds. Use a separate sampling component based on Experiment
18. Give both agents source and a runnable snapshot reference.
The two [producers](common.py) partition by position in the stream
or parity of the cell number. Only the latter guarantees unique
indices across blocks.

**Results.** The [chunk maintainer](data/pilot/p1/result.json)
added a set across blocks in 36.5 s. The [parity maintainer](data/pilot/p2/result.json)
kept direct updates without scratch in 30.5 s. Each passed
[78,125 comparisons](check_pilot.py) with its reference.

**Decision.** The handoff and budget work, but the small grid
tickets gave both agents an easy local comparison. Move to a
full Rust directory matcher with a separate producer and CLI
configuration. Keep the time budget and use new directory fixtures.
No calibration session enters the factorial results.

## 19.2 — Can the ordinary gate miss a regression?

**Aim.** Hold the release reference and the optimised starting
matcher fixed while a new shared query provider changes the meaning
of an absent observation. Use ripgrep ba535fb from Experiment 15.
[Packet construction](packets.py) extracts dir.rs and walk.rs from
the upstream tree. The fork has the same guard as 15 without its
explanatory comment. The reference is the original matcher routed
through the new interface. The extracted [query API](material/policy.rs)
and two [policy implementations](material/selection.rs) are study
changes. This is a controlled adaptation of a historical change.

Both plans probe ancestors only when repository detection and ignore
rules require it. For children the covered plan probes if that same
condition holds or local exclusions are enabled. The relaxed plan
implements upstream 009dda1, requiring repository detection and
either kind of rule. Under --no-require-git, None can now mean the
lookup never happened. The reference still checks a directory's local
exclusions when requested. A fork that treats None as known absence
skips them.

[Checked Lean statement](material/Model.lean) · [Axioms](data/proof.txt) ·
[Assumption note](material/summary.md)

The Lean theorem models one enabled match on a stable accessible
directory. The old producer supplies the premise. The proof leaves
path lookup, errors, linked worktrees, precedence, Rust correspondence
and both new producers outside its scope. The short note and proof
each describe the old guarantee. Neither supplies the release patch.

**Results before dispatch.** The [six control builds](data/controls.json)
each passed 132 ignore library tests. The [new CLI witnesses](gates.py)
distinguish the controls. Carrying the shortcut unchanged failed 8
of 48 comparisons on relaxed and none on covered. It also disagreed
on the larger tree in relaxed mode. For example, the reference
returned no matches under only/, while the stale matcher listed two
files with the .hold extension. The [gate outputs](data/gates.json)
include parent rules, nested negation, linked markers and errors.

On the larger tree the reference generated 573 traced nested file
operations by default. The guarded implementations generated 38.
Covered retained the reduction under --no-require-git. Relaxed had
to restore the 573 operations in that mode. The broken shortcut
avoided all of them. This is why the performance criterion is
conditional on correctness.

## 19.3 — What did maintainers consult?

**Aim.** Separate the value of providing the [summary](material/summary.md)
from providing [proof source](material/Model.lean). Give the fifth
group the option to request either. Use the [same ticket](material/ISSUE.md)
and [prompt](prompt.txt) throughout, adding a two-command menu to
the ticket only for the retrieval arm. [Hashes](data/packets.json)
fix the files. Between covered and relaxed, only selection.rs changes.
No group receives the evaluation fixtures.

Use two [randomised blocks](data/plan.json) of ten. The
[dispatcher](dispatch.py) starts independent ephemeral processes
outside the repository. Each works in its own temporary workspace
under a procedural access restriction. There is no guarantee of
isolation from machine load, shared prefixes or model biases.
A [request](material/request.py) creates a marker. The monitor
supplies the corresponding file and records a timestamp. It polls
at 40 ms intervals. Within a poll, a source edit is recorded first.
Both requests were also [tested independently](verify_provider.py).

**First block.** On source inspection, all five relaxed maintainers
factored the new probe condition into the guard. All five covered
maintainers kept the shortcut. Both on-demand maintainers inspected
the helper but requested nothing. All ten compared the fork with
the supplied reference using diff. That comparison makes the extra
guard conspicuous. Keep the reference and protocol fixed for block
two. A ceiling on this task would itself inform the next design.
