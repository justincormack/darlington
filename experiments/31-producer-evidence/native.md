# Native calls and reserved timing inputs

Invoke [native.py](native.py) from this directory with the operation (`pair` or `bitmap`), frozen scalar key and other worker keys in that order. Include changed builds as additional keys. Each key must supply `0.so` and `32.so` in `../../.lake/e31/KEY/`, exporting `worker`. The Python driver compiles [native.c](native.c) and [probe.S](probe.S) and writes `data/native-OP.json`. Use `--output PATH` for a new run. Use `--test-only` to skip timing and default to `data/tests-OP.json`. Only execute local experimental workers. Child processes contain common mistakes such as faults, hangs and ABI violations. They provide no security isolation.

Each worker and placement has its own test process and ten-second timeout. Successful completion requires 5,950 pair calls or 1,432 index calls. Lengths include 0 through 131, larger powers of two and neighbours, and the last 32 lengths through the contract limit. Calls use independent shift-and-add counting on deterministic random words, a repeated word, alternating zero and all bits set, and all bits set throughout. For pairs with n through 67, move a single transition through every possible position. For the index, initialise output with pseudorandom words and compare every slot. Run each case at both the beginning and the end of a region bounded by inaccessible pages. Mark input read-only, including the entire mapped area around a short input. For empty input the upper-edge pointer points into the guard. Check output padding for modified bytes.

A single-threaded assembly caller switches to a separate stack, loads distinctive nonvolatile registers and checks their values, stack restoration, direction flag, x87 control and MXCSR control. Guard pages surround the temporary stack. Check paint outside the return slot and the permitted 4,096 bytes below entry RSP. Alignment leaves eight painted bytes before the lower guard and part of a page above the return address. Reads there, restored writes and transient register or stack excursions can escape observation. These probes sample actual executions. Admission still requires checking the instructions.

Time only keys passing both placements, with one process per pad and the same hashed shared objects loaded simultaneously. Keep the runtime addresses. Measure elapsed nanoseconds for batches using CLOCK_MONOTONIC_RAW around ordinary indirect calls. No validation runs inside each batch. Pair timings include the accumulation of returned values. Index calls reuse scratch. Report times per complete call. Use three independent shuffled pools of 32 inputs each, generated from seed 310031 plus class number.

| Class | Lengths | Pool repeats per batch |
| --- | --- | ---: |
| short | 0 to 31 | 24,576 |
| tail | One of the two odd lengths in each consecutive group of four from 129 to 256 | 1,536 |
| stream | Maximum minus 0 to 31 | 2 for pairs, 32 for index |

The pair stream traverses nearly 32 MiB per pool. The index pool reuses about 3 MiB including output. Its streaming label describes the traversal, with no claim that the data miss the last-level cache.

Warm each candidate once per class with a full batch. For each pad, permute class and candidate order with seed 310031 plus pad. Reverse the previous random order for every second retained round. Pin to logical CPU 7 by default. Keep raw rounds and discard rounds with estimated busy time over 10% on its SMT sibling according to Linux processor accounting. The estimate excludes idle, I/O wait and duplicate guest time. Short rounds can be below the accounting resolution. Stop at 11 accepted rounds per class or 44 attempts and retain the achieved count. No control of frequency, thermals or other cores is assumed.

The summary includes median time and median absolute deviation in nanoseconds and corresponding statistics for each worker's within-round ratio to the scalar baseline. The largest median ratio across both placements and all three classes is the score. These observations quantify exclusion cost for a fixed corpus. They contain no estimate of search effects or of the cost of running the checker in the application.

Harness development began at 15:37:02 UTC, 26 December 2026. A pilot through 15:39:27 on temporary scalar C workers passed both operations. An intentional one-past read faulted in the upper guard, and a callee that zeroed RBX failed the nonvolatile-state check. Pilot workers and results were excluded from the study.
