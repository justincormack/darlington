# Audit or repeat Experiment 15

## Audit the published record

Run from experiments/15-conditional-evolution in a checkout containing
[Experiment 14](../14-software-evolution/). Use Python 3.13 with NumPy.
The following commands need no network access, Rust build or local
checkout of ripgrep.

```bash
python3 audit15.py --history
python3 audit15.py
```

The first checks the maintenance decisions, test results and the
two-file counterexample at all 31 states. The second also recomputes
the timing and cost tables. On the original measurement host,
`python3 audit15.py --local` checks the saved executable hashes, the
input trees and all source states reconstructed from the local Git
objects. It also reruns both policies on the proposals. No consistency check can establish a maintainer's knowledge.

## Repeat the recorded choices

Use a fresh checkout and a new work directory. Check the [host
record](data/host.txt). The measurement scripts use Debian, x86-64,
Rust 1.99.1, GNU time and binutils, Git, tar, strace, taskset and
Python with NumPy. The plot uses Matplotlib. Allow about 30 GiB of
free disk. CPU 4 is the client and logical CPU 12 its sibling here.
Change those assignments if needed and record the changed comparison.
Keep other jobs off the host.

Run in this directory. Move old observations aside **only for a fresh
run**. The commands below move them to the new work area so resumed
measurements cannot silently reuse previous data.

```bash
set -eu
export W=$(realpath -m ../../.lake/rust15)
export RUSTUP_TOOLCHAIN=1.99.1 OPENBLAS_NUM_THREADS=1
mkdir -p "$W"
mkdir "$W/previous"
mv data/{steps,builds,timings,prevent,offset} "$W/previous/"
bash setup.sh
cmp data/order.txt "$W/order"
python3 corpus.py
python3 development.py
python3 init15.py
python3 replay15.py
python3 ledger15.py
```

[Setup](setup.sh) retrieves only the pinned history needed for the
replay. During selection the evaluator searched a deeper clone for
candidate changes by subject and inspected the relevant changes,
including the one in the middle. The maintenance agents saw none of
that search. The evaluator exports one step and stages the current
locked dependencies before running either policy. Cargo uses offline
mode during builds. The two agents worked in separate directories
with separate fresh contexts and explicit instructions to avoid all
outside access. The host had no separate access-control boundary.
The [brief](brief.txt) and their own source, scripts and step records
were the common starting materials. An exact repeat uses their saved
decisions. A fresh study of engineering effort would need new agents,
new undisclosed changes and new timing records.

The scripts share the Git, hashing, test and build routines from 14
via [shared.py](shared.py). No Git identities are embedded from the
enclosing checkout. Each step exports upstream, merges B with git
merge-file and applies C independently to the reference. The
original conditional patch is always built or checked by identity
against an already tested tree. The 13 previous fixtures include a
relaxed search with a local exclude file. The independent
[witness](check.py) checks four modes including two that deliberately
disable exclusions. The old upstream suite runs with --workspace
--lib --tests --exclude grep-pcre2. Source hashes include relative
names, executable bits and content hashes or symlink targets.
A cached pending proposal preserves the exact pre-review decision.
Unexpected review requests and test failures stop the run.

## Build and time all delivered states

```bash
python3 measure.py
python3 sections.py
python3 timing.py
python3 preventive.py
python3 carry15.py
python3 layout15.py
python3 diagnostics.py
python3 score15.py
python3 exposure.py
python3 plot15.py
```

Measure only after sealing both decisions at every state. Use one
evolving developer cache per method with CARGO_INCREMENTAL=1. Change
only files whose contents or modes differ. Use an empty target and
the same absolute build path for all clean releases. Rotate arm
order. Keep the test and diagnostic builds elsewhere. The developer
cache population at zero is charged once. Include Cargo startup,
compilation and linking. GNU time records CPU and peak RSS in KiB,
not the simultaneous memory peak of the whole process tree.
Three extra repeats per arm are outside the deployment accounts.
Resume interrupted runs with the same workspace and consecutive caches.

Time a single-threaded rg process with one command per invocation,
including taskset, startup and output to /dev/null. Use warm files.
Verify exact bytes of stdout, empty stderr and status separately
before timing. Check the frozen file hashes. The runner interleaves
the same commands on all arms in a shuffled order within each round.
Raw command times are nanoseconds, in default, relaxed and disabled
order on reserve then reserve2. Each round contains busy and total
tick components for the worker's sibling. Retain all observations.
Time the controls only after the primary matrix. A different kernel,
allocator, directory order or ambient ignore configuration can change
these measurements.

The diagnosis-only NotFound control is generated by [preventive.py](preventive.py).
It preserves unprobed paths and all other errors. The layout check
reuses [the earlier relinker](../14-software-evolution/offset.py)
and checks the address of Ignore::add_child_path directly. Comparisons
are between sources given matching offsets. Moving a section can affect
other functions too.

[Section comparison](sections.py) reads little-endian 64-bit ELF
section headers directly. Check the B and C executable hashes against
the corresponding clean builds. For the allocated comparison exclude
the build ID. Use virtual address, flags, alignment, name, size and
content digest, with no file contents for NOBITS. Report other changed
sections separately. Treat matching pairs as a control for timing
noise. No inference about other linkers or executable formats follows.

[Scoring](score15.py) orders each pair by comparator then candidate.
Positive savings favour the candidate. Ratios are candidate time
divided by comparator time, so smaller is faster. The second, median
and eighth columns are order statistics from nine paired rounds.
Sum commands within each round before taking a median per deployment
and arm. Form history totals by summing these medians. Their ratio
need not equal an average or median of the paired ratios. The paired
bootstrap resamples whole rounds at each state independently. The
price column applies only to the elapsed proxies in effort.csv.

[Exposure](exposure.py) holds the number of invocations constant for
the two single-command scenarios. Its extra-gate column assumes an
additional complete edited validation while retaining upstream's
tests. A dash in a volume column means the measured saving is
nonpositive or the deliveries run identical code. The sibling table
counts logical CPU 12 activity over the timed rounds in /proc/stat ticks,
excluding idle and I/O wait. The table does not cover warm-up runs.

A repeat can differ from the published record in times, counts or
build hashes. Inspect any difference before drawing conclusions.
The published-record checker asserts the original qualitative
outcomes, including triggers and probe counts. It does not require
a new run to reproduce exact performance.

## Reproduce the first failure alone

As a supplementary check after timing, run `python3 stale15.py` to
build the unrepaired shortcut at step 15 in release mode. The
resulting executable is in `$W/binaries/15-stale-release`. Compare
the standalone check on it and on upstream. The former exits nonzero
because ripgrep prints an extra file. All four ripgrep invocations
themselves exit successfully.

```bash
python3 check.py "$W/binaries/15-A-release"
python3 check.py "$W/binaries/15-stale-release"
```

You can run the two-file check on any of these ripgrep executables
without rebuilding the other branches.
