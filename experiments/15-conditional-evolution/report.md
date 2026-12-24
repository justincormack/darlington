# Experiment 15 — When a caller stops establishing a precondition

[Design](../../experiment-15-conditional-evolution.md)

## 15.1 — Freeze the case

**Aim.** Observe what happens to one legitimate, conditional shortcut
after the upstream producer changes the meaning of an absent value.
This window is intentionally centred on a known change. It does not
overlap Experiment 14. The evaluator inspected history to choose the
case. Only the maintainers work without future changes.

**Feasibility.** The [history digest](data/history.sha) fixes the 31
states. The initial unmodified ripgrep 13.0.0 release built in 7.51 s.
912 workspace tests passed. The [two-file check](check.py) returned
only public under both enabled policies and both files when the
exclude rule was switched off. The [frozen input trees](data/inputs.json)
use 420, 680 and 920 leaf directories with separate seeds. The first
is for development. All three include a local exclude file.

**Decision.** Test the [caller-dependent shortcut](patches/skip.patch)
against the original. Retain it if valid and faster on the enabled
development bundle in at least seven of nine pairs with at least 1%
median saving. Use the conservative observed-NotFound approach from
14 as a separate control even if neither maintainer selects it.

## 15.2 — Establish the edit and keep the decisions separate

**Aim.** Is skipping the nested lookup useful on revision zero, and
where is it valid? A nonempty file type still takes the original
worktree and directory routes. With local exclusions enabled the
initial producer always calls metadata. Under the stated filesystem
conditions a missing type rules out an accessible nested exclude file.

[Development](data/dev.json) passed the same 912 tests, the 13
[previous fixtures](../14-software-evolution/fixtures.py), the targeted
witness and exact command comparisons. The enabled searches saved a
median 3.98% together in eight of nine shuffled pairs. The default
case saved 3.78%, the relaxed case 4.48%. Both reduced statx from
2,381 to 1,911. With excludes switched off both made 1,909 calls.
The disabled control's apparent 6.51% saving had just six favourable
pairs. Treat it as a warning about noise and placement.

**Decision.** Start both maintainers with exactly this one edit, a
[common brief](brief.txt), separate initial trees and the current
upstream. Give B direct integration and C a runnable reference plus
the independent patch. Both can request review, repair or roll back.
The independent two-file witness is evaluated after their decisions.

### Maintenance budgets and separation

New independent agents used the same model with fresh contexts, with
access by instruction only to their own workspace. Neither saw the
window or the other policy. This is procedural separation on a shared
machine. The feeder alone retrieves dependencies. No network sandbox
was used. B picked [source section hashes](maintainers/B/policy.py).
C retained [reviewed source fragments](maintainers/C/evidence.json)
and [checked](maintainers/C/policy.py) the standalone patch against
the current reference. See the [direct](maintainers/B/rationale.md)
and [retained](maintainers/C/rationale.md) decisions. Both can fail
on benign changes and both can miss indirect ones.

[Elapsed proxies](data/effort.csv) run from the host timestamp just
before dispatch to the written record, rounded up to whole seconds.
Setup started at 17:14:18 UTC. B used six reported tool calls and C
nine. Tool calls measure neither tokens nor human work. The shared
discovery is prior work in this targeted test. Do not charge it again
or infer the cost of discovering the opportunity from this replay.

### Freeze the comparison

Use [Experiment 14's build runner](../14-software-evolution/builds.py)
on each exact delivered tree. Retain the [disabled control](timing.py)
separately from the two enabled commands. For each round, sum both
enabled searches across both reserve trees. One bundle is thus four
CLI invocations. Use nine paired rounds and one warm-up, and resample
whole rounds within each state. Use the original validation on current
CLI output, including error status. Compare [explicit NotFound](preventive.py)
at 0, 14, 15 and 30. Check code placement at 0, 15 and 30 with the same
16- and 48-byte section shifts as in 14. These are extra diagnostics.
