# Reproducing Experiment 23

Use this directory in a disposable checkout, including Experiments 21 and 22 and the repository's Lean toolchain pin. Dependencies are Lean and leanc 4.37.1, Python 3.13, Matplotlib, GNU binutils and the x86-64 Linux topology in the [manifest](data/plan.json). The CLI trials use codex-cli 0.177.3 with the configured default model. The exact model revision and service-side caches are uncontrolled.

## Inspect and audit without running new searches

```sh
python3 records23.py
python3 records23.py 1F2-runs attempts
python3 records23.py 1F2-runs 1
python3 records23.py 1F2-runs notes.txt
python3 records23.py 1F2-runs prompt
python3 records23.py 1C-partition commands
python3 mechanism.py --check
python3 validate.py --check
python3 audit.py
python3 curves.py
```

Submission numbers start at one, including failures. The first digit in a key is the block. Each [session archive](data/trials/) is compressed JSON with packet identities, timestamps, usage when available, command records, observed source and the results of each completed submission command. An interruption can leave only a command event. A proof may have succeeded on a submission which subsequently failed compilation or testing. Only entirely successful, on-time submissions enter the performance comparison. The [archive inspector](records23.py) displays submitted text without executing it. Treat the text and command logs as untrusted material. Do not execute the logs.

The audit recomputes inputs and oracles, checks the archive split, identities, packet assignments, proof records, gate decisions and pair order, and regenerates the CSV summaries in memory. It does not re-prove the archived programs. The original compiler and benchmark binaries are local build products. The source hashes, linked hashes and worker details for each reserve binary are in [replay](data/replay/) and [placements](data/placements.json.gz).

## Discovery and validation

Use the Experiment 22 [replay instructions](../22-verified-optimisation-search/study.md) through `reserve.py` to rebuild missing historical workers. Keep the archive in that experiment's default work directory. Set Experiment 23's W to a different directory alongside it.

```sh
export W="$PWD/../../.lake/lean23-repeat"
mkdir -p "$W"
python3 discover.py split
python3 mechanism.py
python3 validate.py
python3 pilot.py
python3 controls.py
```

These commands replace their respective data, so use a fresh checkout. Validation expects the exact published historical binaries. In a different environment compare the historical digests and investigate differences before collecting fresh evidence. Recompiling under other compilers constitutes a new experiment.

[Discovery](discover.py) prepares overlapping samples from the archived split. Only the selected historical files and the task instructions are in each temporary directory. To spend new inference on discovery, move the three existing discovery JSON archives aside in the disposable checkout and run `python3 discover.py run`. The resulting predictions are in the watched field. Freeze these before selecting a new validation test. The published summaries refer to the original predictions. The validated investigator edits can be inspected via `mechanism.cases()`. Compare `l_loop___redArg` in the eager and late binaries with objdump and the reference increments around lean_array_uset in the generated Solution.c.

## Replay the scored implementations

Review the work records and sources first. Use a fresh W and move the published replay directory aside because completed session metadata is cached. Allow scratch space for the first binary of every worker, additional placements and object files. Close competing workloads before measurement.

```sh
export W=$(mktemp -d)
mv data/replay "$W/published-replay"
python3 replay.py build place
python3 measure23.py
python3 results.py
python3 audit.py --local
python3 curves.py
```

Replay uses an independent external [checker template](../21-verified-development/Check.in) to establish the public theorem and approved axiom dependencies. Compiled Solution C must match training. Only the driver changes to generate the reserved workloads. Scripted checks locate the call between clock reads and require output agreement with the independent list oracle on edge cases and fresh seeds. This trusts the compiler and runtime and uses aggregate checksums for native behaviour. Reference construction, input generation and final consumption of outputs and snapshots are outside the native clock.

Each [diagnostic](probe.py) is compiled separately. It instruments generated direct calls, checks the same native outputs and samples capacity immediately after the target call. Only the diagnostic records include its counters. A push growth or sharing event indicates possible data movement. Do not interpret moved as exact allocated bytes. The ordinary timed binary has no probe. The offline resource comparison uses the first reserve seed even where a different training seed produced a live warning.

## New search sessions

Optional, incurs inference cost. Use separate work directories and a disposable checkout. Move data/calibration and data/trials outside data first. Run `python3 launch.py pilot` to regenerate the historical packets and the three calibration sessions. Run `python3 launch.py run` to repeat the frozen schedule. The launcher checks the original manifest and skips completed sessions. Use `python3 launch.py freeze` only before a new study. Do not combine fresh trials with old measurements or reclassify them after viewing reserve results.

The [launcher](session.py) pins each process, creates a new ephemeral thread and temporary directory, and instructs it to avoid external sources. This is procedural isolation. CPU affinity, packet digests and logged commands cannot rule out all host, service or model interactions. The CLI supplies usage for completed turns, without the time spent reading a particular file or per-checkpoint inference. Query counts are commands naming the extra file, not proof that its content influenced a decision.

## Reading the tables

- [Effort](data/effort.csv) covers all scheduled turns. Times in [commands](data/commands.csv) include failed attempts. Command steps can overlap authoring, and the gap before a submission is not a measure of pure reasoning time.
- [Choices](data/choices.csv) are fixed by training alone. T includes speculative submissions, V requires the theorem and free ignores only the extra enforcement gate. A selection may be absent. Labels starting with n refer to distinct linked workers evaluated, including blocked submissions. The [fingerprint](../22-verified-optimisation-search/workers.py) uses surviving Solution functions and normalised disassembly. Names and auxiliary functions can separate similar algorithms. Imported work is outside that size measure.
- [Ratios](data/ratios.csv) gives paired class medians by placement. The quartiles refer to per-pair geometric means. The score uses a geometric mean of class medians. The quiet comparison excludes pairs with sibling activity outside idle and I/O wait. For run encoding the reference uses imported executable definitions. The [helper addresses](data/helpers.json) record their sizes and placement separately.
- [Candidates](data/candidates.csv) includes the measured pool. A non-nominee normally has just one placement and cannot earn robust status retrospectively. [Points](data/points.csv) includes misses and the independent score at each checkpoint. [Aggregate](data/aggregate.csv) reports conditional medians. At worker checkpoints reached counts only searches reaching that many workers.
- [Sessions](data/sessions.csv) gives individual outcomes and charged seconds to the first qualifying checkpoint. Success is the final result. Ever in the [cumulative table](data/cumulative.csv) counts successes at any checkpoint. Its command and inference totals charge whole sessions even after a qualifying delivery.
- [Contrasts](data/contrasts.csv) records within-block comparisons at the matching pads. The relative column divides the two placement medians. A faster label requires a margin of at least 5% at each matched pad, with both candidates inside the storage budget. This descriptive criterion is stricter than comparing the medians. No multiple-comparison significance claims are made.

## Follow-up on encoding

After scoring, [ablation.py](ablation.py) extracts each B encoder and changes only the reservation argument to 64 slots. [stress.py](stress.py) checks the same six programs on two permutations of identical runs. Both use temporary builds in W. With a writable W, run the following to repeat the builds on the original host. Each command replaces its own data.

```sh
python3 ablation.py
python3 stress.py
```

To inspect the archived results without building, use the following commands.

```sh
python3 ablation.py --check
python3 stress.py --check
```

The first command regenerates the paired score table in memory and compares it with the published CSV. The second verifies source and driver identities and prints capacity totals with the singleton runs last, then first. The timing and stress archives are separate from the scored trials.

The original host retains a local compressed copy of reserve and validation build products under `.lake/lean23/build-products.tar.zst` outside Git. To check the linked files again, extract into an empty W with about 12 GiB free using `tar --zstd -xf /path/to/build-products.tar.zst -C "$W"`, then run `python3 audit.py --local`.
