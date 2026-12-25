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

## Audit and recompute

Run `python3 audit.py` for an offline check without inference, Lean
or executing archived code. This checks recorded packet and source
identities, independent threads, ancestry, grading records, dispatch,
oracle checksums, round membership and derived tables. It compares
the published summaries against recomputed copies in a temporary
directory. It cannot authenticate the original logs. Add `--local`
to check the corresponding local binaries while they are available.

To regenerate the CSV summaries in place from the retained data,
run the following commands. The review file records any manual
exclusions. Inherited files at time zero are always ineligible.
A proof-only success can still fail a strategy check.

```sh
python3 strategies.py
python3 score.py
python3 lineage.py
python3 -c 'import fingerprints as f; f.comparison(f.D)'
python3 summary.py
python3 plot.py
```

The plot also needs matplotlib and checks that the two gate curves coincide in this dataset. The optional argument to plot.py
writes a PNG. The following tables serve different purposes.

* [Attempts](data/attempts.csv) retains elapsed time, first observed
  gate times, charged times and turn usage. V means checked with the
  requested implementation. F adds the four runtime thresholds.
  `final` refers to the last file on disk by the deadline. An empty
  time means the milestone was unseen. Compilation with the requested
  executable is approximated by a successful build and source markers.
  The guard column records the first compiling edited file containing
  the eligibility theorem. Reference time zero means a pre-existing reference passed.
* [Cells](data/cells.csv) and [stages](data/stages.csv) aggregate by
  workflow and task. [Histories](data/history.csv) and
  [cumulative costs](data/cumulative.csv) sum work in charging order.
  A positive saving means less work than A within a block. Counts of
  complete families refer to every delivery up to that step. Inference
  counters are whole turns. Reasoning is included in output.
  [Routes](data/routes.csv) compares the two blocked overwrite paths.
* [Forecasts](data/forecasts.csv) places the actual pre-edit text
  beside the first verified result. [Lineage](data/lineage.csv)
  compares declaration text after removing comments and collapsing
  whitespace. [Parents](data/parents.csv) keeps every supplied parent
  separate. Name matching is heuristic and can miss renames or merge
  namespaces. The source inspector and Lean edges resolve examples.
  [Terms](data/terms.csv) compares local Lean type and value hashes,
  including dependencies from the specification. It also compares
  first success to last success within a ticket when they differ.
  Matching hashes are evidence of stability. Generated names can
  change, collisions are possible and equality of semantics is a
  separate question. These extra diagnostics do not grade correctness.
* [Strategy excerpts](data/strategies.csv) support inspection.
  [Runtime](data/runtime.csv) shows median paired ratios and whole
  executable bytes for every proof-passing draft including inherited
  controls. [Allocation](data/allocation.csv) contains separate
  probes and the original linked text size from GNU size.

## Controls and offline grading

After reviewing source, in a separate checkout and isolated environment
with the same pinned toolchain, use these commands to repeat the
checks. These steps replace the recorded evidence.
A full rebuild can consume several GB of temporary space.

```sh
export W=$(mktemp -d)
python3 validation.py
python3 native.py
python3 same_control.py
python3 grade.py
find data/runs -name 'build*.json' -delete
python3 performance.py build
python3 retrace.py
python3 recheck.py
python3 fingerprints.py
python3 allocation.py
python3 audit.py --before-timing --local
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

The original [probe](trace.py) introduced a logging call into a
definition that some proofs unfolded. When that separate file failed
to elaborate, [retrace.py](retrace.py) kept the logical body intact
and attached the logging version via `implemented_by` in the probe
only. It preserves the initial failure in the build record and stores
the same workload and criterion under `retry`. A completed negative
trace is never retried. [Recheck](recheck.py) replays final source.
[Fingerprints](fingerprints.py) imports the native build modules and
records the type, value and local references reachable from the roots.

The [native tools](native.py) compile the unmodified solution with
the matching contract and [harness](tickets/Measure.in). A control
for each ticket uses the identical harness. The checksum includes
acceptance, removed values and all live elements. The independent
Python implementation follows the same deterministic trace generator.
Times cover request generation, the operation and consumption.
Lean's monotonic clock brackets each class inside a native process.
Recorded build durations exclude preparing Spec.lean's initial cache.
Both routes to the same
ticket share one control via [same_control.py](same_control.py).
The [copy probe](allocation.py) recompiles temporary generated C
with counters around array creation and writes for seed 7822, checking
against the Python oracle. It tests the same exclusivity condition
as lean_ensure_exclusive_array in the pinned header. This covers
instrumented sites in Solution.c only. Keep native runs separate from active inference and builds. Rebuilt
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

## Supplemental placement check

After building the published native drafts, run `python3 placement.py`
on the same x86-64 toolchain. This optional diagnostic names three
specific drafts and their linked worker symbols. It adds a retained
padding section, verifies worker addresses and sizes, and records
fresh binary hashes and paired times. The existing results can be
read with `python3 placement.py --show` without a rebuild. Keep these
separate from the original comparisons in times.json.gz.
