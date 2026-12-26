# Pilot C — Bounded initial reservation

**Aim.** Change only 32 to 64 in the [Experiment 24 capped encoder](../../24-typed-low-level/examples.py). Look for a repeatable benefit where the returned storage is legal. Check the boundary and the value of input-derived evidence.

**Result.** No legal class reached the registered 5% margin in either batch. No pair of legal classes reached the ten-point change criterion. Keep this as a resource control. The pilot gives little performance incentive to build discovery machinery for this change.

| Input (limit 32) | Output records | Capacity 32 → 64 | Paired median 64/32, batch 340301 | Batch 340302 |
|---|---:|---:|---:|---:|
| Ten singletons | 10 | 32 → 64 | illegal | illegal |
| Eleven singletons | 11 | 32 → 64 | 1.0340 | 1.0291 |
| Forty-eight singletons | 48 | 66 → 64 | 0.9846 | 0.9890 |
| 48 singletons then 48 long runs | 96 | 134 → 130 | 0.9927 | 1.0089 |
| Same counts in reverse order | 96 | 134 → 130 | 0.9848 | 0.9921 |
| One repeated word, length 321–352 | 11 | 32 → 64 | 1.0219 | 1.0011 |

**Evidence.** Both generated Lean functions passed their original functional proofs. [Threshold.lean](Threshold.lean) proves the 64-slot chain meets the limit of 3r + 32 exactly when at least 11 records are emitted, assuming exclusive consumption after the first push under [this runtime model](../../24-typed-low-level/Bounds.lean). An input longer than ten positive count limits is sufficient by the encoder theorem. The 11 singletons show this sufficient test can miss a legal change. Empty inputs bypass the chain. Prefix density varies strongly in the two 96-record cases yet neither the final capacity nor the contract depends on that order here.

The [link meter](../../24-typed-low-level/Meter.c) on the same Solution.o checked 240 separate output traces across both sizes, including warmups. There were zero push model mismatches or copied live slots. Only the 20 ten-record outputs at 64 broke the limit. A second Python computation checked output digests for both the audit and timing binaries. Runtime correspondence remains conditional on successful allocations, representable sizes, the pinned runtime and the observed ownership pattern. The meter samples traces and cannot establish compiler correctness.

**Method.** Lean 4.37.1 and leanc -O3, CPU 5. Each batch has one warm-up pair then nine seeded pairs in shuffled variant order. Each executable starts fresh and loops 350 or 3,000 times per class in fixed order over prebuilt data, including encoding, digest and release. These are predominantly warm calls. CPU 13 registered no busy ticks across measured pairs. One link per variant and fixed input shapes limit interpretation of small differences. [Recorded observations](raw.json) include SHA-256 identities of generated sources, workers and links.

Run `python3 -B pilot.py` here to check results or `python3 -B pilot.py /tmp/c34.json` to regenerate and time new binaries. [Build](build.py) extracts only the pure generator from Experiment 24. Elapsed author session about two minutes starting 18:55:15 UTC. One proof split and one temporary-directory metadata failure were corrected before recording. The retained run took 4.34 seconds to build, 0.38 to sample and 4.67 child CPU seconds overall. Historical proof and encoder construction are inherited.
