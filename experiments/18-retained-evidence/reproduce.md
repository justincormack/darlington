# Reproduce Experiment 18

Use the experiment directory as working directory. The archived
analysis uses only Python 3.13 and the repository. It reads the
submitted Rust files and the recorded telemetry. It does not run
agent commands.

```sh
python3 audit.py
```

To rebuild and run the recorded submissions, inspect them first.
Use the pinned compiler, Linux and [recorded host](data/host.txt).
The experimental code imports the packet builder from Experiment 08
for the proof project. These scripts require no external dependencies
beyond the toolchains and Python standard library.

```sh
export W=$(mktemp -d)
python3 evaluate.py grade
python3 extra.py
```

The grade step checks binary identity as well as behaviour against
the original host. For new timing observations use an independent
checkout. Timing overwrites the stored panel. Leave cores 4 and 12
free, or adjust the timing script for a different host.

```sh
python3 evaluate.py time
python3 drafts.py
python3 placement.py
python3 score.py
```

[Raw timings](data/times.json) are total nanoseconds for the number
of calls in the fourth field of inputs. The first three fields give
cells, delivered IDs and seed. Each call rotates through 16 prepared
ID lists. Each process times one implementation. Process startup,
sample preparation and final cell hashing are outside the timer.
We retain order, input and sibling activity in every block. Every
implementation in a block must agree on the final digest. Round
zero is an unscored warm-up. [Performance](data/performance.csv)
shows median ns per call, paired ratios to the task control, second
and eighth ratios and number of losses. A smaller ratio is better.

## Recreate the information conditions

[Dispatch](dispatch.py) runs **32 live agent sessions**, which
consume inference quota. Skip this step when auditing the recorded
study. A fresh replay requires an authorised local Codex CLI and
a separate checkout. The original packet hashes, prompt and schedule
are committed. Each run uses a new temporary directory and a fresh
ephemeral thread. Only the supplied Rust component is graded. The
runner polls it every 50 ms and records nonempty content changes.
A timeout kills that process group and preserves the last observed
nonempty file. Infrastructure failures should be examined separately.

To generate the development pilot and the hidden controls from scratch
and make an independent set of submissions, use the following in a
fresh copy. Keep the archived data outside the new data directory.
The historical notes reflect the original pilot. Leave them unchanged
for a direct replication. Review the submissions before compiling.

```sh
set -eu
export W=$(mktemp -d)
mv data "$W/original"
mkdir data
rustc +1.99.1 --edition=2024 -O pilot.rs -o "$W/pilot"
taskset -c 4 "$W/pilot" > data/pilot.csv
python3 packets.py
cmp data/packets.json "$W/original/packets.json"
python3 controls.py
python3 dispatch.py
python3 evaluate.py threads
```

Use the grading and timing commands above after reviewing the
submissions. The [session records](data/sessions/) contain the final
source, timestamped edit hashes, shell command strings with status,
final message and aggregate usage. Commands are untrusted historical
data. Never execute them as part of an audit. Only the [hashes of
thread IDs](data/threads.json) are retained. Runtime observations
and agent outputs need not match across replications.

Input tokens are cumulative over the session, including cached
prefixes reused between calls. Subtract cached input to obtain
uncached input. Output includes reasoning tokens. The recorded
counters include CLI scaffolding. They measure billed-resource
categories without a conversion to currency. Identical time limits
allow different amounts of inference. The CLI's configured default
is used throughout. The JSON event stream provides no immutable
backend revision or random seed.

For a fresh study, review each implementation and label it in
[decisions.csv](data/decisions.csv). The labels in this checkout are
specific to the delivered patches. Record a fresh host description.
Run the optional evidence regeneration measurements when the machine is
quiet. The plot requires Matplotlib. Grading and timing do not.

```sh
python3 effort.py
python3 review.py
python3 audit.py
python3 plot.py
```

The packet file counts in effort.json include ISSUE.md and smoke.rs
for the sparse change. Its copy times are single observations. Each
proof pair is a fresh project followed by a cached build, and each
pilot pair is compilation then execution. All four durations are
reported in nanoseconds. The archive records observations from the
measuring host. Timing the commands elsewhere is a new measurement.

[Draft recovery](drafts.py) extracts Rust text from literal shell
here-documents and requires the exact recorded file hash. No shell
command is evaluated. Review this Rust as well before rebuilding.
A fresh session using a different editing method may require manual
draft recovery. Keep first passing content and final passing content
times distinct. The paired draft checks were added after observing
multiple versions and are outside the primary runtime comparison.

The [layout follow-up](placement.py) is specific to the archived
submissions. On a fresh trial choose applicable implementations
before running that separate diagnostic. It changes only the linker
build ID length, using 4, 20, 36 and 52 bytes. The analysis removes
instruction addresses, displacements of RIP-relative references
and numeric addresses before symbolic targets in disassembly.
A digest covers the named region, including compiler-generated
code within its boundaries. The script reports the median paired
time for s30 divided by the time for each named implementation.
