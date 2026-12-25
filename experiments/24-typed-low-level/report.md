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

## 24.2 — What can ordinary Lean guarantee?

**Aim.** Connect the two limits to the pinned runtime. Distinguish logical array equality from storage identity.

**Checked results.** [Bounds.lean](Bounds.lean) proves that no function on ordinary Lean arrays can recover the requested capacity of every empty reservation. Reservations of zero and 32 both denote the same empty array. A theorem over values alone loses this information. The file therefore gives an executable transition model and checks the following conditional results.

- Starting with at most 32 slots and consuming the accumulator exclusively after the first push bounds capacity by the maximum of the initial reservation and twice the number of pushed records. This implies the new bound. Reserving an exact count in advance also works under that ownership condition.
- For destructive operations on at most n live words with no newly saved aliases, an initial snapshot costs at most n copied words. A unique initial array costs zero. Consecutive aliases can break the bound.

**Connection to execution.** In the linked runtime, lean_array_push compares capacity with the live length for an exclusive buffer and **twice** that length for a shared buffer. It expands when capacity is at most that threshold. lean_copy_expand_array selects either the existing capacity or twice capacity plus two. It copies the live pointer slots. Header functions in lean/lean.h use lean_ensure_exclusive_array for indexed updates and pops, including pops inside an imported shrink. These observations concern this build, successful allocations and representable array sizes on x86-64. They are implementation assumptions in the theorems.

Sharing only the final push can even break the capacity bound. [Witness.lean](Witness.lean) builds 67 words starting at 32 slots, then returns both versions across one more push. The model predicts 270 slots for 68 results against a limit of 236. The native [control](data/controls.json) checks both sequences exactly and measures 270 slots and 67 copied words. The last push doubles a half-full buffer.

**Checker.** The [link probe](Meter.c) wraps the nonexclusive copy entry point and push, counts live slots once per detach and tests each observed push transition. The [caller](meter.py) samples the actual returned capacity. Growth volume can overlap detached volume. On all three original lengths the copy counts agree with the direct probe for both ownership modes. The empty-reservation design moves 1,004 live slots in nine growth events at length 2,048 with zero detached words. A cost model charging only detaches misses that work by design.

**Decision.** Use sampled checks for the agent trials. Ordinary Lean checks the functional theorem. The resource theorems cover traces satisfying the stated hypotheses. The compiler has no checked obligation to emit such a trace. Link wrapping can reach separately compiled calls, but misses internal calls, other primitives and manual reconstruction unless covered separately. Exercise the cross-module case before scoring. Treat unclassified copy strategies as unknown. There is no proof of native resource compliance from these tests.
