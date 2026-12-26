# Matched replay

**Aim.** Price finding and discharging the same opportunities and test how much the differing candidate streams distort the result.

**Outcome.** In the [ordered replay](data/replay.json) the shared symbol index cost 16.8 µs and matching 13.5 µs including traversal (2.64 µs alone, 0.07 µs disabled). Dictionary lookup of supplied evidence cost 0.74 µs against 39.5 µs to infer facts across all 36 bindings. Checking 18 positive witnesses took 22.2 µs. Rechecking and generating all 18 including source and build receipts took 165.7 µs. Automatic replay including generation took only 160.8 µs because it skipped five sealed bindings. Machine timings are medians of nine means of 100 repeats on CPU 2 in one warm Python interpreter. Building the symbol index starts with parsed JSON. These timings exclude Lean and linking, shared prerequisites.

The [independent preparation](data/preparation.md) took 10.13 s to locate 22 relevant invocations and another 12.35 s to provide 16 proofs for four evaluation modules. K/M use these witnesses. For the forced replay only we added the two obvious development witnesses. The matcher sees no witness index. It ignores an indirect alias and nominates two indirect observers. Five seals block propagation but remain independently checkable.

| Route | Nominations | Checked changes | Warm µs | Preparation required |
|---|---:|---:|---:|---|
| K | 22 | 16 | 149.6 | locations and evidence |
| M | 23 | 15 | 152.7 | evidence including its construction search |
| P | 22 | 11 | 134.0 | locations |
| G | 23 | 10 | 136.3 | none after construction |

**Interpretation.** Across 256 tiny repeated modules with zero, 16 and 256 matches, G took 87, 184 and 1638 µs against 0.07, 92 and 1523 for P. Absolute scanning time was small but comparable to the useful work in the sparse case. Differences in route totals understate its cost. The ordinary rustc -O control reduces wrapping addition of zero to a register move and return.

**Checks.** All inferred proofs equal independently supplied proofs on common bindings. The control suite rejects wrong sites, paths, profiles, operation, permissions, extent, repeated schedule and opaque input. Regenerating expected commands detects omitted, altered and stale-link output. The checker trusts well-formed closed modules, registered primitive semantics and native correspondence as scoped in the pilots. Receipts bind commands to source and binaries. They do not prove the Python checker. Reproduce with `python3 replay.py` after rebuilding both links. Joint rule, checker and harness work ran approximately 18:59:30–19:01:48 UTC including setup and controls. An initial timing run preceded extending the negative tests.

![Search and named application costs on replicated modules](scale.svg)

## Follow-up after portfolio freeze

What would it take for the narrow G route to recover the omissions observed in the factorial comparison? Independently vary two small changes in [diagnose.py](diagnose.py). Follow local identities of kernel references when matching. Permit analysis to inspect the actual producer behind a seal when it is present. Keep the source, checker and generated worker contract fixed. [Raw observations](data/ablation.json) include the resulting nominations and omissions.

| Kernel aliases | Inspect sealed producers | Legal changes | Useful sites | Total µs |
|---|---|---:|---:|---:|
| Off | Off | 10 | 5 | 137 |
| On | Off | 11 | 6 | 154 |
| Off | On | 15 | 9 | 194 |
| On | On | 16 | 10 | 209 |

These warm totals start with prepared analysis environments. More successful applications cause more generation work. The comparison is diagnostic, developed after seeing misses. No reserve policy was changed. Inspecting the actual producer recovered four useful sites, including three large pack calls. Alias recognition recovered one sparse update. The independently authored automatic method also recovered all ten without seeing the reserve. This is evidence for following **available** caller facts in this language. No route recovered the opaque external policy.
