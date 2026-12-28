# Native library measurements

Use the training command from the worker's directory with a private output directory.

```sh
python3 ../bench/run.py --train --cpu 3 --out /tmp/my-trial base.rs candidate.rs
```

Assembly uses the same command with .S files. The first entry is the denominator.
Training uses three shuffled blocks per placement and 256 batches per observation.
Only the evaluator runs the following commands from this directory after nominations.
Choose a fresh record name and build directory for each replay.

```sh
python3 reserve.py --out build --name baseline ../A/base.rs ../B/base.S
python3 report.py baseline > baseline.md
```

See [baseline results](baseline.md), [raw observations](baseline.csv) and
[manifest](baseline.json). Each source contributes one worker.o. The exact commands
are in run.py. Both links use the same worker object with different padding immediately
before it. A separate rebuild of both sources matched all four executable hashes.
The public C adapter uses baseline SSE2 for GCC's combined two-word store. Worker
instruction limits apply to the separately exported worker.

Python computes the natural sum by powers and reduces once. The driver compares
every symbol, including vmadd when present, on each input and 363 extra boundary
cases. It checks input preservation and sentinel-protected output at capacities
0, 1, 2, 3 and UINT64_MAX. These checks precede warmup. They cannot rule out
unobserved memory effects. The loop calls the separately compiled adapter with
capacity two and a reusable two-word destination, with no LTO. The driver measures
elapsed CLOCK_MONOTONIC_RAW time including loop overhead after 16 warmup batches.
CPU 6 on AMD Ryzen 7 255 was pinned. Sibling 14 busy ticks from /proc/stat cover
the whole process invocation and can miss short activity at 100 Hz.

Each 4096-request batch is shuffled. Small rows draw a one-bit x and three
16-bit coefficients. Other rows draw all four at 128 bits. Initial and shifted
mixes contain 3072 and 512 small rows respectively. Training uses seed 35210.
Reserve uses 350001–350009 and 351001–351009. The evaluator shuffles all 36
block, mix and placement combinations and shuffles the executable order within
each, including a second invocation of executable 0 as control. No samples dropped.
Each scored observation repeats 2048 batches. Tables give median ± unscaled
median absolute deviation. Equal weights average both times per block before
forming the ratio. A faster or slower verdict needs both placement medians
strictly below 0.95 or both above 1.05. Other comparisons tie.

Diagnostics repeat 64 batches. All baseline timed cap-zero requests returned 254 (zeros appear in the untimed edge cases) and
capacity three always fails. Standalone routine costs are non-additive.
User-mode perf estimates subtract a one-batch process from a 2049-batch process
on the first seed per regime, averaging both placements. JSON stores instruction
and cycle pairs by source, placement, then short and long run. CSV times are
total nanoseconds. Baseline harness work ran approximately 12:06:35–12:10:15
UTC on 28 December 2026, including preliminary training smoke runs. The scored
run used 4.22 CPU seconds and 4.40 seconds elapsed.
