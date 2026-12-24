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
