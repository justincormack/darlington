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
