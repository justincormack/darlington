# Experiment 03 — Static selection

## 1. What disappears?

Can a proof-carrying interface give exactly the direct call? [Predictions](NOTES.md) and
[wrapper](Static.lean) use the existing stride theorem. Run `python3 selectbench.py`
here. It generates five separate Lake builds in `../../.lake/selection/list`.
Each subdirectory retains Policy.lean, ir.txt, Policy.c, object disassembly,
linked runCase disassembly and trial. Use `nm`, `objdump --disassemble=sparse_checked`
and `cmp {direct,static}/trial` there. Add `--analyse` to regenerate just the
[summary](data/static-summary.csv) from [samples](data/static.csv).
Times are nanoseconds per batch in raw files, per invocation in summaries.
See [host](data/machine.txt). Calls include an early summary, two digests overall,
fresh inputs and lists, and final releases. We check both aggregate digests against
Experiment 02's Python model, including three warmups.

The proof disappears. The wrapper and direct policy have identical generated C
and byte-identical executables here. IR, C and the linked caller show one direct
sparse_current call with no validator or mode test. Index checks and reuse tests
remain in the loop. All paths build the same Core module with both kernels and
import the proofs. [Linked functions](data/symbols.csv) differ. Passing 1 still
calls applyUpdate, retaining the switch and all branches. The checked path
retains classify and writeFrom via the snapshot fallback even though the separate
snapshot entry disappears. The runner checks the call and symbol evidence.

| Path | 4,096 total µs | 32,768 total µs | 32,768 update µs |
| --- | ---: | ---: | ---: |
| Snapshot | 52.3 | 438 | 47.8 |
| Direct | 49.9 | 412 | 16.2 |
| Proved | 49.5 | 418 | 16.4 |
| Mode | 50.7 | 426 | 17.0 |
| Checked | 53.1 | 446 | 47.2 |

The proved update takes 34% of snapshot time at both sizes. Paired whole-pipeline
ratios of 0.940 [0.910, 0.960] and 0.953 [0.928, 0.978] straddle our practical
threshold. Validation spends the saving. Eliminating the dispatcher simplifies
the binary, but these runs give little reason to expect a large speedup from
that alone. Even identical executables give different sample medians.
