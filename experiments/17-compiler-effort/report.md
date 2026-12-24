# Experiment 17 — Can source optimisation replace compiler work?

[Plan](../../experiment-17-compiler-effort.md) · [Host](data/host.txt)

## 17.1 — Scope and controls

**Aim.** Separate target attainment from a change in marginal return
to the compiler. The grid and ripgrep reuse source work from 07–12.
The third case is the Unicode table generator shipped in the Rust
1.85.0 source tree. It builds independently with a [locked dependency
set](unicode.lock). A feasibility run on Debian unicode-data 15.1.0-1
produced byte-identical tables twice (6,372 reported table bytes).

**Decision.** Use complete table generation with local Unicode data.
Keep optional test-file generation outside this workload. In all
three applications keep ordinary release as the target and use
ThinLTO as the high-effort configuration. In 12 the reported PGO
ratios B/A and D/C were both about 0.968. Combined gains there are
consistent with little interaction on a proportional scale. Test
the interaction directly here.
