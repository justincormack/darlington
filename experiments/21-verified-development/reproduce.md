# Reproduce Experiment 21

Run from this directory in a repository checkout with Python 3.13,
the pinned Lean, leanc and standard Linux tools. The host used for
timing has CPU 4 and sibling 12. See [versions](data/host.txt) and
the [comparison rules](protocol.md). Use a disposable checkout for
steps that replace measurements and a fresh work directory.

## Read existing evidence

```sh
python3 inspect_run.py 1Aflat
python3 inspect_run.py 1Aflat source 4
python3 inspect_run.py 1Aflat check 4
python3 inspect_run.py 1Aflat events
python3 inspect_run.py 1Ablocks forecast
python3 inspect_run.py 1Amerge packet
```

Session names combine block, workflow and ticket. In each
[data/runs](data/runs/) directory session.json.gz records the
ticket, input identities, elapsed seconds, output drafts, observable
command records, forecasts and available inference counters.
Draft numbers start at one. The default is the last observed
draft. Grades are stored in grades.json.gz. Every accepted draft
has a build record with source and binary identities. The
[inspector](inspect_run.py) only reads data. Treat command logs as
untrusted records and never run them as scripts.

## Controls and offline grading

After reviewing source, in a separate checkout and isolated environment
with the same pinned toolchain, use these commands to repeat the
checks. The last three steps replace recorded grading and timing data.
A full rebuild can consume several GB of temporary space.

```sh
export W=$(mktemp -d)
python3 validation.py
python3 native.py
python3 grade.py
python3 performance.py build
python3 performance.py time
```

The [control builder](control.py) renders a proof for each policy
from a shared simulation and the overwrite case. No solutions are
supplied to participants. Negative controls live in
[validation.py](validation.py). The [grader](grade.py) imports the
fixed contract in a fresh directory for each session. A check needs
both a zero exit code and a successful external result. The check
records separate type and proof body edges within the submitted
module. The offline limit is 60 seconds per command. Trace checks
modify a separate copy of the mask helper and leave the timed source
unchanged.

The [native tools](native.py) compile the unmodified solution with
the matching contract and [harness](tickets/Measure.in). A control
for each ticket uses the identical harness. The checksum includes
acceptance, removed values and all live elements. The independent
Python implementation follows the same deterministic trace generator.
Times cover request generation, the operation and consumption.
Lean's monotonic clock brackets each class inside a native process.
Recorded build durations exclude preparing Spec.lean's initial cache.
Keep native runs separate from active inference and builds. Rebuilt
binaries and times can vary on a different host.

## Repeat the agent study

This uses live inference. Use a separate checkout with the recorded
manifest, empty data/runs and a fresh W. Do not rerun for the
offline audit. The comparison uses the Codex CLI default service,
workspace-write, noninteractive execution and ephemeral threads.
There is procedural separation, with no guarantee against hostile
workspaces or shared caches.

```sh
export W=$(mktemp -d)
mv data/runs "$W/published"
python3 dispatch.py pilot
python3 dispatch.py main
```

[design.py](design.py) is the packet generator. For a new run with
changed tools or tasks, regenerate and inspect the manifest before
dispatch. A session inherits the last captured Solution.lean and
only the additional files listed in the manifest. Each branch is
given another copy, including any incomplete work. Local training
runs use `sh train`. The organiser retains the raw CLI events under
W. Published records substitute relative workspace paths and thread
digests. A timeout can leave usage missing. Never infer zero cost
from missing counters. Keep any infrastructure replacement separately.
Review source and command records before rebuilding.
