# Independent implementations and native evaluation

[Designated groups](regions.csv) · [Evaluator state maps](premises.md) · [Source costs](data/authors.csv) · [Paired timings](data/timings.csv)

## Source capture

[commission.py](commission.py) used seven ephemeral CLI sessions starting 16:51:26 UTC on 26 December 2026. Each received the ABI, computation and language assignment in its own temporary directory with a write-once source snapshot script. No example code, builds, feedback or preferred counting method. The ordinary Rust worker P1 had no explicit SIMD. P2 and P4 were assembly, P3 Rust intrinsics, P5 LLVM IR, Q1 Rust intrinsics and Q2 assembly. Assembly and intrinsic authors were asked for AVX2. Authors worked concurrently, with all sources held by the evaluator for staged release. The CLI sandbox and this protocol do not prove isolation. The files data/KEY.json.gz preserve each packet, thread digest, commands, usage and frozen text. All sources matched their snapshots and the initial files were unchanged. The 175 s source target preceded the launcher limit of 180 s. Q2 froze at 175.272 s, 0.272 s late. Its completed turn and snapshot were recorded before the launcher killed the process at 180.014 s. Retain this overrun in the inventory and exclude Q2 in a strict 175 s sensitivity comparison. No repairs or replacements.

The independent sessions converged on bit-sliced carry-save accumulation in all seven main sources. This provided a different composition from the direct public nibble reductions, with substantially less algorithm diversity than the language assignments might suggest. P1 has two sets of planes and spills, P2 aligns the body after peeling, P3 rotates through a load on the continuation path, P4 uses an advancing pointer, P5 an index and a 64-bit nibble shift. Q1 scans the interior and Q2 peels both ends. P2, P4, Q1 and Q2 use opposing table offsets in their unsigned absolute-difference reduction. The others combine two plain nibble lookups. The scalarized P1v group uses POPCNT. See the actual roles and carry requirements in [premises.md](premises.md).

Each source was frozen and retrieved before its first lowering. [lower.py](lower.py) imports the previous builder. Each data/KEY.json binds the source, build script, tools, commands, wall and CPU costs, and both SHA-256 identities. Assembly used GCC 14.2.0, Rust used rustc 1.99.1 and IR used clang-19 19.1.7 (target triple override warning). GNU ld 2.44 linked both placements. Suffix v denotes O1 for new compiler sources, with O3 the primary build. P5 and P5v are byte-identical at each placement. Kept them as a timing noise control. The three public pair binaries match the original Experiment 31 native records at both placements. The public scan is Experiment 28 vector.rs rebuilt with the same shared-object recipe. There are 15 build keys, 30 observations and 28 distinct linked hashes. A second independent output directory reproduced all hashes.

## Native checks

Every key passed both placements on both launches. The [pair caller](../../31-producer-evidence/native.md) ran 5,950 protected calls per key and placement, with reference and workload seed bases changed to 320031. The [scan adaptation](scan.c) of the [Experiment 27 caller](../../27-representation-optimisation/driver.c) ran 782 guarded calls with seed base 320032, including the extra size, layout and maximum-query patterns in hidden27.py. It compares every output with a separate bit-prefix oracle. Both use read-only mappings, guard pages, child timeouts and nonvolatile GPR checks. Only the pair caller checks a separate painted stack and floating-point control state. These probes can miss interior out-of-range reads and restored writes.

[states.py](states.py) recorded 278 steady iterations across both placements with GDB 16.3. Each observation has actual header and branch stops, registers, flags, all YMM contents, the P1v array where relevant, and a final return or query output. Six additional first-iteration branches precede the nominated steady headers. Both aligned and shifted buffers occur, with length and seed varying by placement, so these observations are for testing roles only. The independent arithmetic replay regenerated input words and checked progression, collective prefixes, carry lanes, table register values, cleanup state and continuation flags. All matched. Eight intentionally perturbed trace samples failed the arithmetic replay. These are evaluator self-tests, outside the blind checker controls. See [states.json.gz](data/states.json.gz).

## Timing results

[bench.py](bench.py) uses the Experiment 31 paired timer and class schedule on logical CPU 7 of an AMD Ryzen 7 255, excluding rounds with estimated sibling CPU 15 activity above 10%. Each class and placement retained 11 rounds, reversing the previous random order on alternating retained rounds. Three initial pair attempts were discarded. The repeat reversed competitor loading order with the baseline still first. Both runs used the same deterministic input schedules. Pair classes and batch sizes follow the previous protocol. Scan batches contain two full calls (20 for short), with 2,067 words and 1,030 queries per call. Inputs change per attempted round and match within a round. The inherited scan driver warms and validates each worker before timing, checks output again afterwards, and uses CLOCK_MONOTONIC. Pairs use CLOCK_MONOTONIC_RAW. No claim of thermal, frequency or unrelated-core control. Short batches can fall below the sibling accounting resolution.

The table gives the larger of the two placement-specific median paired time ratios for each workload, then the maximum across workloads. Lower is faster. The baselines are scalar base for pairs and public vector for scans. The raw records contain elapsed nanoseconds, actual load addresses, candidate permutations, discarded observations, medians and median absolute deviations.

| Pairs | Short | Tail | Stream | Max | Repeat max |
| --- | ---: | ---: | ---: | ---: | ---: |
| base | 1 | 1 | 1 | 1 | 1 |
| R1 | .785 | .507 | .491 | .785 | .780 |
| R3 | 1.062 | .543 | .509 | 1.062 | 1.060 |
| P1 | .873 | .461 | .385 | .873 | .870 |
| P1v | .946 | 1.005 | 1.053 | 1.053 | 1.051 |
| P2 | .571 | .331 | .397 | .571 | .572 |
| P3 | .740 | .350 | .404 | .740 | .728 |
| P3v | .642 | .352 | .384 | .642 | .643 |
| P4 | .590 | .346 | .386 | .590 | .587 |
| P5 | .736 | .355 | .393 | .736 | .736 |
| P5v | .739 | .354 | .383 | .739 | .737 |

| Scan | Random | Short | Aligned | Repeated | Max | Repeat max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| vector | 1 | 1 | 1 | 1 | 1 | 1 |
| Q1 | .797 | .909 | .802 | .771 | .909 | .893 |
| Q1v | .802 | .968 | .805 | .775 | .968 | .952 |
| Q2 | .733 | .738 | .730 | .729 | .738 | .759 |

P2 led on short, tail and overall in both launches. Stream leadership changed from P5v to P3v, with placement and repeat variation comparable to gaps among several workers. Q2 led every scan class twice. Excluding the late Q2 leaves Q1 with the lowest maximum ratio among the remaining scans. Whole-call timings include paths outside the designated groups. In particular short calls can bypass them entirely.

## Cost and replay

Study-only implementation sessions summed to 929.77 elapsed seconds, including 898.61 to source freeze, on a 180.02 s parallel critical path. CLI usage was 398,743 input tokens (339,269 cached) and 29,903 output. Separate inference, launch, active editing, author CPU and memory costs are unknown. Evaluator work began around 16:50 UTC and ran concurrently through approximately 17:00 UTC, including prep, two harness pilots, debugging, role inspection, trace development, validation and reporting. No route-specific work is charged here.

Building the 15 keys took 0.712 summed wall seconds and 0.628 child CPU seconds. Pair and scan tests plus timing took 10.084 and 0.739 wall seconds after compilation, and 9.708 and 0.726 on repeat. Initial harness children including compilation used 10.147 and 0.856 CPU seconds with peak 51,232 and 37,548 KiB. The repeat scan process inherited the shell's previous child accounting, so its 10.709 CPU seconds and 51,232 KiB include the preceding repeat pair launch (9.781 CPU seconds). Do not add those figures. Raw archives include child accounting and separate trace collection costs. These machine costs are distinct from the evaluator's overlapping elapsed interval.

Run from this directory on the pinned Linux x86-64-v3 host with assertions enabled. The first three commands rebuild local objects and audit archived measurements and traces. The remaining commands replace measurement files and execute native workers, so use a separate scratch checkout for them. GDB needs permission to debug a child. Do not rerun commission.py for replay.

```sh
python3 lower.py
python3 states.py audit
python3 audit.py

python3 bench.py pair
python3 bench.py scan
python3 bench.py pair repeat
python3 bench.py scan repeat
python3 states.py
python3 audit.py --write
```

[Pair raw](data/native-pair.json) · [Scan raw](data/native-scan.json) · [Pair repeat](data/repeat-pair.json) · [Scan repeat](data/repeat-scan.json)
