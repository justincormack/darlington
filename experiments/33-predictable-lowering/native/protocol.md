# Native procedure

Frozen after two public pilots and before scored measurements on 26 December 2026. Adapted from the independent callers in [27](../../27-representation-optimisation/driver.c), [31](../../31-producer-evidence/native.md) and [32](../../32-vector-semantics/corpus/bench.py). Host is Linux SysV x86-64-v3 with 4096-byte pages. Pin CPU 7 and monitor SMT sibling 15. Use one GCC O3 caller and dynamically load the same linked objects as the separate lowering study. Only the global text symbol `work` may appear in the dynamic symbol listing. Record SHA-256, recheck it around timing, and verify one stable within-page entry offset per placement with a 32-byte shift modulo 64. A key needs two passing guard runs and the verified placements to qualify.

## Admission

One fresh process per key and placement with ten-second timeout and core dumps disabled. Tests are for these local research workers only. There is no security isolation. [probe.S](probe.S) adapts the E31 single-threaded probe to all six integer argument registers and both integer returns. It saves and checks RBX, RBP, R12–R15, RSP, DF, x87 and MXCSR control state. Count writes relative to the entry RSP by scanning stack paint. Check paint below the allowed 4096 bytes and above the return slot. Leave eight bytes below the allowance for 16-byte call alignment. Inaccessible pages bound the mapping. The greatest changed depth is a sampled lower bound. Transient excursions, reads in padding and restored writes can escape observation. These dynamic tests supply no proof of resource bounds or of untested calls.

Use read-only input and queries, disjoint output, guard pages on either side of each mapping, and output paint outside capacity. Run at either edge, plus a one-element offset at lengths 0–32. Include 0 through 131, larger powers of two and neighbours, and the final four lengths through the task bound. Replay every seed's timing pool once under the same guards before admitting a build. The worker sees no oracle or metadata.

* B has up to 8192 words and 8192 ranges. Pass an inaccessible pointer in the unused sixth argument. Compare every result to differences of a bit-at-a-time prefix array. Include full, empty, same-word, crossing and last-bit ranges, random, short, aligned, repeated, all-zero and all-one patterns and an extra grid with zero and maximum query counts.
* C and D have up to 131072 words. Filter low bits in order, count and add in unsigned 64-bit arithmetic. Check the returned count, sum and selected prefix. Allow any suffix inside the full output capacity. Exercise all/none selected, alternating, duplicates, mixed and extreme densities and clusters. D uses complementary low bits so the selected positions match C.
* T has up to 131072 words. Sum per-byte counts from a scalar table for each adjacent XOR. Include constant words, alternating extremes and a single transition at each possible position for lengths 2 through 67.

## Timing

Use seed 330009 only on public pilots. Score 330031 through 330035, one fresh process per task, seed and placement. Permute placement order per seed and class order per process. Warm every worker with one batch per class. Measure monotonic raw elapsed nanoseconds around complete indirect calls, including any worker preparation and return. Consume both integer return fields for compact and the single return for T. Caller allocation, input generation, validation, loading and initial warmup are outside timed regions. Alternate element alignment with a one-element shift by seed and pool index. Reuse the pool over rounds. Inputs vary by seed. The stream pool totals nearly 32 MiB.

| Task | Class | Input per batch | Calls |
| --- | --- | --- | ---: |
| B | random, aligned, repeated | 2048 + seed mod 31 words, 1024 + seed mod 7 ranges, ordered random endpoints, word-rounded endpoints or groups of four equal queries | 4 |
| B | short | Same counts, lengths 0–119 clipped at the upper endpoint | 64 |
| B | five | 4096 + seed mod 17 words, five random ranges | 256 |
| C, D | mixed, sparse, dense, clustered | 32768 + seed mod 31 words, 50%, 4%, 96% selected or alternating runs of 64 with shifted phase | 24 |
| C, D, T | short | Shuffled lengths 0–31, compact with mixed selection | 65536 |
| T | tail | Shuffled 129 + 4i or 131 + 4i for i = 0–31 | 4096 |
| T | stream | Shuffled 131072 − i for i = 0–31 | 32 |

Each round randomly orders all passing workers or reverses the previous accepted order on alternating rounds. Keep only complete rounds with zero sibling busy ticks, excluding idle, I/O wait and duplicate guest time. Short intervals can be below accounting resolution. Stop at seven accepted rounds or 28 attempts per class. An incomplete seed cannot contribute a vote. Pair within round to the fixed fully optimised Rust task baseline. Take the median ratio per seed. Each placement/class needs at least four seed medians at or below 1.05. At least four over 1.05 means slow, otherwise unresolved. Require all cells to pass. Report the largest median across seeds as a descriptive statistic. Apply no scoring repeats, re-selection or pooling across placements.

The native verdict covers this admission and performance endpoint only. Commitments, static resource checks and correspondence are separate.
