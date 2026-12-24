# Reproducing Experiment 14

## Check the committed records

From this directory run `python3 audit14.py` with Python and NumPy.
It regenerates the ledgers and score tables in a temporary directory
without network access, builds or a checkout of ripgrep. Use
`python3 audit14.py --history` for maintenance alone. On the original
measurement checkout add `--local` to verify the first-parent sequence,
reconstruct every delivered tree and hash the release executables and
workloads. These checks establish internal consistency. They cannot
independently establish when someone saw a piece of information.

## Repeat the measurements

Use this directory in a fresh checkout. The scripts that measure and
score write to data/. The [recorded host](data/host.txt) used Debian,
Python 3.13, NumPy, Rust 1.99.1 with Cargo, GCC, Git, curl, tar,
GNU time, binutils, perf, strace, Matplotlib and taskset. Match the CPU and sibling
assignments in common.py and runtime.py or record the change. Run
benchmarks serially. Keep the build targets on one filesystem with
at least 30 GiB free. Do not race a second session in the same tree.

## Scope of a rerun

The manifest, policies, manual reviews and reserved results are now
public. The commands below replay the **recorded decisions**. A
new prospective trial needs a new history, independent maintainers
and an unopened workload. Do not give maintainers this report.

The original feeder kept the bare clone and manifest under the
evaluator. It exported a tree at a time, without Git objects or
remote refs, to separate offline workspaces. The agents had separate
empty conversation histories, the same [brief](brief.txt), their own
maintenance method, authored scripts and that branch's records. They
were instructed to stay in their assigned directories. The machine
allowed broader access. We used process instructions and offline Cargo,
without a network namespace or filesystem sandbox. Only the evaluator
fetched upstream and locked dependencies. The runner used Git archives
and content hashes for the three logical branches. B merged edits with
git merge-file and C applied patches to A. No upstream pushes or pull
requests were made.

## Setup and discovery

Run from this directory. Preserve the setup digest separately if
checking a regeneration against the committed manifest.

```bash
set -eu
export W=$(realpath -m ../../.lake/rust14)
export RUSTUP_TOOLCHAIN=1.99.1 OPENBLAS_NUM_THREADS=1
mkdir -p "$W"
bash host.sh
bash setup.sh
cmp "$W/order" data/order.txt
python3 corpus.py
python3 make.py
python3 variants.py o
python3 sample.py
python3 variants.py pool exclude
python3 dev.py discovery o pool exclude
python3 variants.py pool-exclude
python3 dev.py both o exclude pool-exclude
python3 fixtures.py o pool exclude pool-exclude
python3 - <<'PY'
from common import *
for a in ['o','pool-exclude']:
    query(W/a,'train',1,extra=['strace','-c','-o',D/(a+'.stat'),'-e','statx'])
PY
```

The disposable edit was one trailing newline in crates/core/main.rs
after the workspace tests. The published setup sets the Git ceiling
from the start. The initial discovery also ran a manual inspection
of read sizes and cargo check while diagnosing the closure type error.
The diagnostic samples require working local perf events. Skip sampling
to reproduce the measurements alone. Do not compare sample counts
directly with wall time. The training executable used for sampling
was built before the subsequent rebuild of o for tests.

## Replay

```bash
mv data/steps "$W/recorded-steps"
python3 init14.py
python3 replay.py
python3 ledger.py
```

The runner resumes at the first missing step and needs
the last delivered B tree and base in the work area. For a partial
replay, never remove isolated completed steps. The recorded review
files unblock exactly the steps where a human or agent had to inspect
a change. C's updated script becomes effective after step 10. The
runner stops on unrecognised checks, merge errors or disagreements.
Keep failures for inspection. The source hash covers each relative
filename with its executable bits and content digest or symlink target.
It excludes empty directories, timestamps and Git metadata.

## Build and time

```bash
mv data/builds "$W/recorded-builds"
mv data/runtime "$W/recorded-runtime"
mv data/placement "$W/recorded-placement"
mv data/offset "$W/recorded-offset"
python3 builds.py
python3 runtime.py
python3 semantics.py
python3 placement.py
python3 offset.py
python3 compile_summary.py
python3 score.py
python3 plot14.py
```

The moves preserve previous observations in a fresh checkout. Omit
the moves when resuming an interrupted run with the same work area. Use unchanged Cargo targets and no
external compiler cache. The runner reconstructs the frozen source
for each selected state, verifies its identity and updates only changed
files. It can reconstruct B from the same patches because every
delivered tree matched C in this study. A different replay may need
additional patches. All three developer targets persist. Clean builds
use the same absolute path across arms, an empty target each time,
no target sharing with tests and no overlap with timed searches.
GNU time provides user and system CPU and maximum RSS in KiB for
the command and its children. The RSS field is not the simultaneous
peak of the entire process tree. A dev build with zero units still
pays Cargo startup. Build records retain the compiler unit list and
the binary crate's codegen options on rebuild.

Each timing includes taskset, process startup, search and exit.
The reserve uses one consistent source tree and directory enumeration
order on this filesystem for all arms. Check it with the same working
directory for all builds. Upstream directory traversal and ambient
Git and ignore settings may affect reproducibility across machines.
The fixtures use temporary directories. Exact captured bytes and
status are compared within each step. Do not require byte-for-byte
timings, directory order or build hashes across hosts.
