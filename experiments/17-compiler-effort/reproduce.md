# Reproduce Experiment 17

Run in experiments/17-compiler-effort on a checkout containing the
other experiments. To audit the stored tables, use Python 3.13 with
NumPy. The chart uses Matplotlib.

```bash
export OPENBLAS_NUM_THREADS=1
python3 audit17.py
python3 plot17.py
```

This requires no local application checkout, Rust builds or network
access. On the original host add --local to check the binaries,
sources and input files and regenerate linked-code measurements.
A table audit cannot establish that the workload represents a
different application, target or deployment.

## Prepare a new study

Use an independent checkout. The following steps replace measured
data in that checkout. Use a new work directory. Check [host versions](data/host.txt)
and CPU topology. We used Debian 13, Rust 1.99.1, Python 3.13,
NumPy 2.2.4, GNU time, tar, Git, binutils, and Debian unicode-data
15.1.0-1 in /usr/share/unicode. The Experiment 05 input model also
imports the project's Lean tooling. The runner pins runtime jobs to
CPU 4 and records activity on CPU 12. Adjust both to match the host.

Use Experiment 12's existing source trees or run the following
from this directory if absent. Only its source and corpus inputs
are needed. After source retrieval only Cargo fetch needs network access.

```bash
set -eu
export RUSTUP_TOOLCHAIN=1.99.1 OPENBLAS_NUM_THREADS=1
export W=$(realpath -m ../../.lake/rust17)
old=$(realpath -m ../../.lake/rust12)
mkdir -p "$old"
mkdir "$W"
if [ ! -d "$old/rg" ]; then
  git clone --depth=1 --branch 15.1.0 https://github.com/BurntSushi/ripgrep.git "$old/rg"
fi
git -C "$old/rg" cat-file -e 'af60c2de9d85e7f3d81c78601669468cf02dabab^{commit}'
if [ ! -d "$old/tree" ]; then
  curl -fsSL --retry 2 https://codeload.github.com/rust-lang/rust/tar.gz/4d91de4e48198da2e33413efdcd9cd2cc0c46688 -o "$W/rust.tar.gz"
  echo "ff4d794646745861866beaefe244f5537e66e1143cba1af0316fc1eb467dee6b  $W/rust.tar.gz" | sha256sum -c -
  mkdir "$old/tree"
  tar -xf "$W/rust.tar.gz" --strip-components=1 -C "$old/tree"
fi
mv data "$W/published"
mkdir data
bash ../14-software-evolution/host.sh
python3 sources.py
python3 inputs.py
cmp data/inputs.json "$W/published/inputs.json"
for app in rg grid unicode; do
  (cd "$W/trees/$app/O" && cargo fetch --locked --target x86_64-unknown-linux-gnu)
done
```

The [source recipes](sources.py) extract ripgrep with git archive.
The generator is a standalone copy of src/tools/unicode-table-generator
from the Rust archive with unicode.lock installed as Cargo.lock.
The grid library and driver come from 06, including later receiver
changes. The executable instantiates only the selected service. The
O and I versions share all library modules. D applies 10's safe
joined transformation. No profile-specific source changes are made.

## Build, check, measure, analyse

Run the following sequentially with a quiet host. Builds use
the same absolute source and target paths. Keep the work directory
exclusive to these scripts. The build runner removes only its own
build and target subdirectories before starting a new cell. An
interrupted cell restarts at the clean build. Fully recorded cells
are skipped, so use an empty data directory for fresh observations.

```bash
python3 build.py 0 rg,unicode,grid cheap,release,thin
python3 build.py 1 unicode,grid,rg cheap,release,thin
python3 build.py 2 grid,rg,unicode cheap,release,thin
python3 workloads.py grid rg unicode
python3 measure.py grid rg unicode
python3 suites.py
python3 bridge.py
python3 sensitivity.py
python3 placement.py
python3 audit17.py --local
python3 plot17.py
```

[Build records](data/builds/) include arguments, actual main rustc
code generation flags, crate names, file identities, wall ns, user
plus system CPU seconds and peak RSS in KiB. The recorded command
also has --target-dir pointing to the shared cleared target at run
time. The warm command must compile zero units. Build CPU time is
summed across workers. Peak RSS is the maximum reported by GNU time,
not their simultaneous sum. Preserve all three observations. Binary
execution uses the first validated build of each tree.

The [runtime runner](measure.py) shuffles cases and edit states within
rounds, then all configurations for a job. Round zero warms files.
The other nine rounds are analysed. The grid CLI does three further
warm-up streams and reports time per complete stream with hex input
parsing outside the clock. It checks a digest on every call. The two
other jobs launch fresh processes, redirecting output streams to
/dev/null after exact-output checks. Unicode also writes a source
file. Search uses one thread. Both file copies were newly created
from the pinned partition, with their own page-cache populations.

[Bridge search](bridge.py) adds O2 if an application has any state
without an O1 pass. If triggered it rebuilds O2 three times and
collects a fresh four-profile runtime panel including the same
reference. Use that panel for the extended within-application choice.
Keep the original three-profile panel for interaction and primary
qualification conclusions. Do not combine unpaired timing rounds
from the two panels.

In file names and tables, cheap means release with opt-level 1,
middle means opt-level 2, release means the ordinary release profile
and thin means release with ThinLTO. Caller and inner denote the
two cumulative edits. The [sensitivity analysis](sensitivity.py)
keeps the same three states and paired rounds. It adds two post hoc
checks, using clean original release throughout and requiring the
median of each job to qualify individually. It also reports the
lowest and highest observed full sequence times including replay.

The [placement diagnostic](placement.py) uses a separate Cargo target
and four sizes of a linker build ID. Run all three primary profiles
on the grid caller edit, then compare O2 to original release on
the clean tree. Clear the target before changing the source, even
when copying a tree preserves the original timestamps. The diagnostic
rechecks the 17 traces for every executable and digests on every timed
stream. Nine measured rounds follow warm-up. Compare the two named
routines in objdump output, removing addresses of instructions, RIP
displacements and numeric targets of symbolic references. Retain
symbolic offsets, mnemonics and other operands. An equal digest
applies only to that normalised region. The diagnostic builds do
not enter pipeline selection or build costs.
