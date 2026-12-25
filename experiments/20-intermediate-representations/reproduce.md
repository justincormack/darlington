# Reproduce Experiment 20

Run from this directory in a repository checkout. [Host versions](data/host.txt)
include Lean 4.37.1 and Python 3.13.5. No mathlib or Lake build is
required. The original experiment used Linux, the Elan toolchain in
the repository root and CPU 4 for the native measurements.

## Inspect the evidence without executing submitted code

```sh
python3 audit.py
python3 inspect_run.py s04 times
python3 inspect_run.py s04 source 2
python3 inspect_run.py s04 check 2
python3 inspect_run.py s04 events
```

The last two commands can produce substantial output. Draft numbers
start at one. The default draft is the last. Each session has a
result.json manifest, observations.json.gz containing source snapshots
and observable command and message records, and grades.json.gz with
diagnostics, durations and dependency edges. The sessions use only
Solution.lean for submission. Treat records as untrusted data. Never
re-execute command strings from the log.

The [audit](audit.py) checks packet nesting, hashes, assigned jobs,
timestamps, budgets, recorded theorem checks and table arithmetic.
It does not establish correctness of a proof by itself. To check the
proofs again after source review, run the following in a suitable
isolated workspace.

```sh
python3 recheck.py s04
python3 recheck.py
```

The second command rebuilds all assigned packets and all captured
drafts in a temporary copy. It compares outcomes, axiom reports and
accepted dependency edges. It expects the same compiled packet
identities as the recorded host. Each solution build and external
check has a separate time limit. The check requires a successful
process exit as well as the completion marker. A failing example can
still leave later commands in the module executable.

## Rebuild the experiment in a separate copy

Use a clean checkout to keep the original records. These commands
replace generated files in that copy.

```sh
export W=$(mktemp -d)
python3 prepare.py probe
python3 prepare.py freeze
python3 bench.py
python3 score.py
python3 reading.py
python3 reuse.py
OPENBLAS_NUM_THREADS=1 python3 plot.py
python3 audit.py
```

The prepare steps rerun the control proofs and negative tests,
render the claims and verify packet differences. The [benchmark](bench.py)
combines the exact Task and Steps definitions with the local Run
harness, removing the redundant import. It records source, C and
executable hashes. A new environment can change binary identities
and timings. Matplotlib is only needed for the chart. The plot axes
are set for the published data.

## Run new agent sessions

This uses live inference. Use another empty work directory and a
separate checkout. Move the original data/runs directory out of
the experiment before invoking dispatch. Keep the manifest for an
exact repeat. Run the following stages in order.

```sh
export W=$(mktemp -d)
mv data/runs "$W/published"
python3 dispatch.py pilot
python3 dispatch.py rotation
python3 dispatch.py score
```

Check every submission and command history before running grade.py
in an isolated workspace. Then regenerate the tables and audit.
The [dispatcher](dispatch.py) uses independent ephemeral CLI processes
and disposable temporary directories. It prebuilds only the assigned
modules and verifies packet hashes before launch. The full CLI
event stream stays under W. Published observations use relative
workspace paths and omit service thread identifiers in favour of
digests. If a block stops, investigate the error before resuming.
Completed sessions are skipped. Archive any permitted replacement
separately under the [frozen policy](protocol.md). New agent results
can differ from the published ones.
