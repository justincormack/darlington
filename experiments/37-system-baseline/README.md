# Reproduce Experiment 37

See the [report](report.md), [selection](selection.md), [scoring contract](registration.md) and [worker brief](client/TASK.md). Run from this directory on the [recorded Linux configuration](data/host.txt) or register a separate machine. The original dependency sources remain under their upstream licences. Each [patch](workers/) is cumulative against the pinned redb archive. Use one, never apply successive checkpoints on top of one another.

## Reconstruct the accepted system

From this experiment directory run `./accepted.sh /path/to/new-directory` with a destination outside any Git checkout. This downloads the pinned release, retains its executable as `ref`, applies [B1 CP3](workers/B1cp3.patch), and checks the release build against the [confirmed SHA-256](data/confirmation/B1cp3.sha256). A fresh reconstruction matched both recorded executable hashes. For just the unmodified source use prepare.sh.

## Rebuild

First copy this directory to a disposable location outside the repository, preserving workers/ but starting with empty data/evaluation and data/confirmation directories. Use a new work directory outside the repository, a warm OS cache and an otherwise idle physical core. The client stores temporary populations under `~/.cache/darl37` on persistent storage. Source, target directories and unrelated upstream tests can live on tmpfs. Requires Cargo and rustc 1.99.1, GNU/Linux tools including time, git, curl, flock, taskset, Python 3, and perf and rustfilt for diagnostics. Use the recorded release compiler and standard allocator. Core 5 and its sibling 13 should be free. Avoid concurrent benchmarks.

```sh
root=$(mktemp -d)
./prepare.sh "$root/base"
bash challenge.sh "$root/base"
./prepare.sh "$root/repeat"
# Use a disposable copy of this experiment directory to avoid replacing the recorded results.
bash pilot.sh "$root/base/target/release/client37" "$root/repeat/target/release/client37"
python3 faults.py "$root/repeat"
bash profile.sh "$root/base/target/release/client37"
bash build.sh "$root" workers/*.patch
bash code.sh "$root"
bash test-finalists.sh "$root"
bash postcheck.sh "$root"
bash evaluate.sh "$root" evaluation
python3 lifecycle.py data/evaluation
python3 audit.py evaluation
# Record the new provisional ID or reference in provisional.txt before confirmation.
bash evaluate.sh "$root" confirmation
python3 lifecycle.py data/confirmation
python3 audit.py evaluation confirmation
```

See the [interruption log](interference.md) for the CPU 13 and compiler activity gate. The controller resumes past existing complete raw blocks. Run inside a fresh copy as above. If an interrupted process leaves a truncated file, archive it outside the score directory before resuming. The audit requires exact development binary matches, so a toolchain or platform port needs separate identities and baseline. For the economic ledger include clean.time and both pilot timing records, plus timing files for any discarded runs. Invoke economics.py with the chosen ID. The summaries in analyse.py accept development, layout or a scored phase followed by an ID.

Rebuilds reproduce the submissions, not independent model behaviour. For fresh trials, stage.sh constructs development directories under the same root from a fresh base. The historical packet used pair.py at f5026b3. The evaluator adds an explicit 10 s timeout. The worker message specifies the assigned directory, reading TASK.md first, initial use of profile.txt if supplied, timestamps, exclusive lock and no delegation or outside inspection. The C assessor has a five-minute read-only prediction task except for ASSESS.md. Run freeze.py with the root to export the tagged submissions from those directories. Do not show fresh workers the study report or logs. For new research use new reserves.

The manifest carries private Git identifiers and timestamps. Use the portable patches and binary hashes for replay. Scored CSV filenames give worker, checkpoint and population. Arm 0 is reference, 1 is changed. In normal runs order is execution order within pair, timestamp precedes client invocation. Recovery rows instead label writer via arm and flag whether reader path equals writer path in order (both reads are reference for arm 0), with timestamp after read. Rep −2 is exit/recovery, −1 is checked warm-up, 0 onwards uninstrumented by perf. CPU and wall are cumulative nanoseconds, RSS and peak KiB, I/O and length bytes. Lifecycle summaries use separate medians so stage totals may differ slightly. Zero amplification denotes no logical writes, consult absolute writes. Build, challenge, test and evaluation time files give elapsed, user, system seconds and peak KiB, except pilot and repeated clean build which use GNU time defaults. Scores use median paired ratios, not ratios of marginal medians. Intervals resample seven full repetition blocks within each fixed history, independently by population (2,000 draws, seed 378). They exclude population, placement, selection and worker uncertainty.

## Nested replay and diagnostics

The first submission A1cp1 qualifies for the registered scope comparison. Capture only read-only u64 to byte-slice point descents. In a diagnostic process keep one cloned PageImpl per page number, safe here because the input database is immutable during all 32 batches. Record each page index and encoded query in order. Time only the replay loop after capture. Verify counts and a result digest across paired replays. This measures elapsed time in a different build with a compact page directory and without dependent cache lookups. The actual caller comes from the ordinary evaluation binaries, using foreground less open for point. This includes transaction and table creation, query generation and digest work. System uses all four complete lifecycles.

```sh
for tag in base test-A1cp1; do
  dst="$root/trace-$tag"
  mkdir "$dst"
  cp -r "$root/$tag"/{src,redb,Cargo.toml,Cargo.lock} "$dst"
  python3 nested/inject.py "$dst"
  cargo build --release --locked --manifest-path "$dst/Cargo.toml"
done
taskset -c 5 python3 nested/measure.py "$root"/{base,trace-base,trace-test-A1cp1}/target/release/client37
taskset -c 5 python3 diagnostic.py "$root" base A1cp1 A1cp2 A1cp3 B1cp3
# Substitute the provisionally selected ID for ID after confirmation.
bash placement.sh "$root" ID
```

Diagnostic counters use development files and the measured executables. The linker-note control creates separate executables and records representative addresses. Neither diagnostic feeds selection.
