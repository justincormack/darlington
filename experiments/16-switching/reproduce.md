# Reproducing Experiment 16

## Check the published evidence

Run here in a checkout that includes experiments 14 and 15. Python
3.13 and NumPy are sufficient for the table audit. Matplotlib draws
the chart. The first command needs no network or Rust installation.

```bash
python3 audit16.py
python3 plot16.py
```

The audit checks the frozen choices, provenance, activation record,
fallback drills and all ten derived tables. On the measurement host
with the original files, also run the following to verify local
executable and input hashes and rebuild the Git trees.

```bash
export W=$(realpath ../../.lake/rust16)
export H=$(realpath ../../.lake/rust15/history)
python3 audit16.py --local
```

## Repeat the same switches

Use a fresh checkout. Measurements below replace the published records
in that checkout. Use an empty absolute work directory. The [host
record](data/host.txt) gives tool versions. The scripts assume x86-64
Linux, Git, tar, rustc and Cargo 1.99.1, Python and taskset. Check that
CPU 4 and sibling 12 match the intended hardware. Use an idle host.

```bash
set -eu
export W=$(realpath -m ../../.lake/rust16)
export H="$W/history"
export RUSTUP_TOOLCHAIN=1.99.1 OPENBLAS_NUM_THREADS=1
mkdir -p "$(dirname "$W")"
mkdir "$W"
mkdir "$W/previous"
mv data/{builds,runs,eager} "$W/previous/"
git init --bare -q "$H"
git -C "$H" fetch -q --depth=40 https://github.com/BurntSushi/ripgrep.git "$(tail -1 ../15-conditional-evolution/data/order.txt)"
python3 - <<'PY'
from prepare import *
for i in STEPS:
    export(ORDER[i], W/'export')
    replay.fetch(W/'export')
PY
bash ../14-software-evolution/host.sh
python3 corpus.py
python3 schedule.py
python3 prepare.py
python3 validate.py
python3 switch.py
python3 timed.py
python3 mixed.py
python3 eager_git.py
python3 score.py
python3 plot16.py
python3 audit16.py --local
```

The publication used Experiment 15's existing history and dependency
cache. The historical anchor for discovery was its step-zero upstream
release. For an exact decision replay keep the two original pilot
files. A new binary from the same sources can differ in hash. To
repeat discovery separately after preparing the releases, use the
commands below. They save new samples outside the published record.

```bash
python3 - <<'PY'
import pilot, shutil
inputs = pilot.D/'inputs.json'
pilot.D = pilot.W/'fresh-pilot'
pilot.D.mkdir()
shutil.copy(inputs, pilot.D)
pilot.pilot(pilot.W/'bin/0-R')
pilot.BASE.remove('-a')
pilot.D = pilot.W/'fresh-discovery'
pilot.D.mkdir()
shutil.copy(inputs, pilot.D)
pilot.pilot(pilot.W/'bin/0-R')
PY
```

To study a different selection sequence, freeze new decisions before
reserve timing. The published audit expects the original schedule
and fallback events. A new schedule may require different accounting.

## What is timed

Each measured source is exported at the specified first-parent step.
Cargo runs offline with a lockfile, default release flags, eight jobs
and persistent targets. One separate shared debug target runs
workspace library and integration tests excluding grep-pcre2 plus
the [existing fixtures](../14-software-evolution/fixtures.py).
Inspect the distinct command paths in [prepare.py](prepare.py) and
[validate.py](validate.py). The input generator writes ASCII records
and a separate expected count digest. No writes to these inputs are
allowed while a mapped search runs.

[switch.py](switch.py) uses private detached Git checkouts. It records
real source operations, checks the index against each built tree,
and times activation with already prepared files. Full build and test
durations are measured once per unique source and added at first need
by [account.py](account.py). Thus a cold delay is a sum of measured
operations. It was not observed on one continuously blocked request.
A cached delivery needs a hash check and canary. There is no copying
to a remote machine. The fallback uses a deliberately mismatched
release, never a corrupted executable. The check is a consistency test.

Each [timed cell](data/timings.json) holds a warm-up then nine rounds.
Round durations are nanoseconds, including process startup, taskset
and output to /dev/null. Exact output is checked separately. The
second, median and eighth ratios compare the candidate with R within
the same round. The 18 deployment periods are projections of this
smaller set of measurements. The additional [mixed batch](mixed.py)
measures actual sequences at one of those periods. The controls were
added after the primary observations and do not affect the schedule.

For the representative caller check, inspect the actual linked
executables at step 15. The hexadecimal sizes come from nm.

```bash
symbol='<rg::args::ArgMatches>::searcher'
for version in R M; do
    exe="$W/bin/15-$version"
    nm -S -C "$exe" | grep -F "$symbol"
    objdump -C -d --disassemble="$symbol" "$exe" | grep -c 'call.*is_present'
done
```

## Repeat and file controls

Run `python3 audit_repeat.py` on the published checkout to check the
second set of ten tables and the two follow-up tables. The [repeat](repeat/)
uses the same published pilot, schedule and input hashes. The second
run followed the recipe above in a separate export using a local
fetch of the same pinned Git history. The chart reads both sets of
period estimates.

To repeat the controls, keep the two work directories intact and
use the same filesystem for both. Set W to the first one and OTHER
to the second. Run from the first experiment directory. Use a fresh
work area for each complete study, as the aliases are created once.
The control uses GNU objcopy and regular Linux hard links. Neither
command modifies existing input file contents.

```bash
python3 cross.py "$OTHER"
python3 copies.py "$OTHER"
```

The cross records each event as build, file set, mode, nanoseconds,
minor faults and major faults. The aliases record copy index, mode
and nanoseconds. Indices 0 and 1 are the two existing file sets,
and indices 2 through 7 come from six further runs of the generator.
The retained inode numbers check that there were 32 distinct files.
