# Reproduce Experiment 22

For the scored searches, matched proof trials, held-out timings and
offline audit, see the [study guide](study.md). The instructions
below reproduce the pilots.

Use a disposable checkout of the repository, including Experiment 21,
with the pinned Lean, leanc, Python 3 and GNU binutils. Run from this
directory. The scripts replace their respective records under data/.
Use a fresh work directory for generated source, object files and
executables.

```sh
export W=$(mktemp -d)
python3 controls.py
```

[controls.py](controls.py) imports the external checking template from
Experiment 21 and instantiates it with the public target and answer.
[common.py](common.py) reads the archived queue reference, checks its
source identity and matches the contract. No agent sessions are needed
to reproduce the evaluator controls.

## First native sweep

With W set as above, run these commands on the recorded x86-64 Linux
host with CPU 4 and sibling 12 available. Avoid competing load.

```sh
python3 build.py
python3 workers.py
python3 measure.py
python3 analyse.py --local
```

Use `python3 analyse.py --check` alone to check archived identities,
coverage, oracle sums and summary without compiling or timing. The
raw [build records](data/builds.json) link generated source, C and
executables. [workers.py](workers.py) selects linked functions with
names defined in Solution.c, removes instruction addresses and
normalises symbolic destinations and RIP displacements. It preserves
registers, names and local offsets. Hash equality is a grouping
heuristic. Distinct hashes can represent equivalent implementations.

The [raw timing records](data/times.json) include one warm-up
(round zero) and nine scored pilot rounds. Each round shuffles
candidate pairs and order within a pair, using one seed for both.
[measure.py](measure.py) checks the complete class checksum of each
native process against [oracle.py](oracle.py). This is finite testing.
Inputs are built before the timer, outputs and any retained snapshot
consumed after. Timings include any release performed before the
second clock read. The generated C is checked for clock placement.
For compaction, class pairs are sparse, half, clustered half, dense,
and short half. Even indices transfer ownership and odd indices
retain a snapshot. For queues the four classes are high occupancy,
alternating, sparse and bursty. See the two Main.lean files for exact
sizes and generators.

The summary uses a median paired ratio per class and their equally
weighted geometric mean. Q1 and Q3 refer to the nine per-round
geometric means. These describe dispersion, not confidence intervals.
Blank trailing class columns are inapplicable to the queue. Worker
bytes sum linked function sizes. Text bytes include the runtime.

## Checked library pilot

```sh
python3 library.py
python3 analyse.py --library --local
python3 sensitivity.py
python3 capacity.py
python3 robustness.py
python3 plot.py
```

Run the full sequence in the same W. The library run regenerates
the identical compaction baseline. Each candidate file embeds one
of the two proofs from compact/ and defines a capacity function,
target and proof instance. See [builds](data/library-builds.json),
[linked workers](data/library-workers.json) and [times](data/library-times.json).

The [sensitivity run](sensitivity.py) uses x86-64 text padding of
0, 16, 32 or 48 bytes ahead of Solution.c and checks the linked
fold symbol with nm. It changes Main.lean to rotate the classes
and records one warm-up and ten measured rounds in
[data/sensitivity.json](data/sensitivity.json). The [capacity probe](capacity.py)
uses a separate harness with C instrumentation after the target
call. It checks the output again at seed 227001. The plot needs
matplotlib. Check both sets of published summaries without building,
timing or using any model service with the following commands.

```sh
python3 analyse.py --check
python3 analyse.py --library --check
python3 robustness.py --check
```
