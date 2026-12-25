# Experiment 24 — Resource guarantees and typed machine-oriented representations

[Plan](../../experiment-24-typed-low-level.md)

## 24.1 — Can we reproduce the two failures?

**Aim.** Establish controls for testing stronger resource guarantees. Use the same Lean 4.37.1 sources, external functional proofs and native checks as [Experiment 23](../23-property-discovery/report.md). Rebuild the examples and repeat the trials on the original host. These are replications on the same inputs.

**Results.** The [matched comparison](data/matched.json) holds each run-length encoding loop fixed and changes its initial reservation to 64. Each ratio uses seven measured pairs after warm-up. Ranges span four placements. The last columns show total capacity across five outputs of 109 runs each in the [order test](data/stress.json.gz).

| Original loop | Adaptive / fixed time | Singletons last | Singletons first |
| --- | ---: | ---: | ---: |
| 1B | 0.811–0.915 | 640 | 30,545 |
| 2B | 0.822–0.941 | 670 | 30,545 |
| 3B | 0.807–0.923 | 650 | 30,545 |

The fixed controls used 650 slots in either order. The old budget is 1,795. Each prefix failure also violates the new individual bound of 359 slots, with 6,109 reserved. All six programs returned the right records. See the [raw timings and builds](data/ablation.json.gz).

The [compaction probe](data/mechanism.json) again measured the following live slots copied at nonexclusive indexed writes. The eager version keeps a reference in case the update is discarded. The delayed version decides first.

| Words | Eager, either ownership | Delayed, unique | Delayed, snapshot |
| ---: | ---: | ---: | ---: |
| 128 | 16,128 | 0 | 128 |
| 512 | 261,120 | 0 | 512 |
| 2,048 | 4,182,016 | 0 | 2,048 |

**Conclusion.** Keep the new per-call limits of three slots per specified run plus 32 and one input length of detaches. Both reject the intended examples without forbidding a legitimate snapshot. These measurements cover selected inputs and direct calls. Next check coverage across helpers and the runtime's actual growth policy.
