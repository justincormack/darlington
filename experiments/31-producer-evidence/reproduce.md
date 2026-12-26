# Replaying Experiment 31

Start in `experiments/31-producer-evidence` on Linux x86-64-v3. The archived [manifest](data/manifest.json) gives each toolchain, command, source and binary hash. OUT is `../../.lake/e31/KEY` and SRC is in [src](src/). The original run used Python 3.13, Capstone 5.0.7, pyelftools 0.32, z3-solver 4.15.4.0, GCC 14.2, binutils 2.44, Clang and LLVM 19.1.7, rustc 1.99.1 and Lean 4.37.1. Use Python with assertions. GDB 16.3 with Python and permission to debug local children is needed only for fresh probes.

## Rebuild and replay without inference

Use a local environment with the Python dependencies. For example, on the original machine Capstone and pyelftools were already installed.

```sh
set -e
uv venv --system-site-packages ../../.lake/e31env
PY=../../.lake/e31env/bin/python
uv pip install --python "$PY" z3-solver==4.15.4.0
./model.sh
python3 build.py base dev index | cmp - data/dev.json
"$PY" corpus.py
"$PY" corpus.py changed
python3 trace.py audit
"$PY" replay.py
"$PY" summarize.py
"$PY" faults.py
"$PY" locations.py
"$PY" diagnose.py
```

The build scripts require identical hashes. See [assembly changes](changes.py) to regenerate the four edited sources. [Replay](replay.py) checks the retired pilot, source identities, register witnesses including the extra progress constraints and 116 distinct primary decisions across the two placements. It re-runs each distinct proposal and verifies its binding and the links to independent reviews and native checks. It requires trusted archives. A digest does not certify correctness. The summaries reuse recorded clock values. The diagnostic scripts print new observations. Only the main comparison decides admissions.

Read any compressed archive with Python's gzip module or, for example, run `gzip -dc data/jobs/RTB.json.gz | python3 -m json.tool`. [First](data/first.json.gz) and [second](data/second.json.gz) contain route, attempts in order, per-placement batches, exact proposals, inferred maps, tests, paths and timings. The mapping report records supplied expressions that matched, unmapped expressions and unmatched registers. A missing step size skips that logical loop. A mapping earns credit only on validation. For a quick example after building, run the following commands.

```sh
"$PY" infer.py ../../.lake/e31/H3/0.so pair
"$PY" -c 'from score import *; print(json.dumps(trial(decode(W/"H3/0.so"),"pair",logical("H3")),indent=1))'
```

## Repeat measurements

Use a disposable checkout for new observations. Run only trusted local experiment code. The fault script deliberately executes incorrect workers in child processes. [Native protocol](native.md) and [trace protocol](trace.md) describe the controls. The following commands replace measurement archives. Keep pinning and sibling conditions comparable. The GDB driver itself is named `../../.lake/e31/trace`.

```sh
python3 native.py pair base R1 H1 P2 H2 R3 H3 P1 P3 R1v H1v P2v H2v R3v H3v P1v P3v
python3 native.py bitmap index RT HT PT RTv HTv PTv
"$PY" nominate.py
python3 trace.py
"$PY" ablate.py
```

## Independent agent sessions

Historical packets, common inputs, completed commands, submissions and token usage are in [authors](data/authors/), [manual sessions](data/jobs/), [reviews](data/review/) and [retired login trials](data/login/). The study used Codex CLI 0.177.3 via the [Experiment 23 launcher](../23-property-discovery/session.py). Sessions are ephemeral and isolated by protocol. The model and server behaviour can change. Commands were run with seats on logical CPUs 0–6. The CLI permitted concurrent launches, including some shared cores. Exact times and outputs are observations.

For a new inference run, use a separate checkout, preserve the two public examples and index baseline, and move all study archives except dev.json and pilot.json aside. This incurs inference costs. Run authors.py with the desired keys in batches of three. Check recording times and language choices before building. Use changes.py only on the original layouts or adapt its exchanges to the new assembly. The following sequence shows the original scoring order with the corrected submission environment. The changed comparison depends on earlier receipts. Skip the automatic-only keys in the maintenance commands if desired. Reproduce old login failures only by inspecting the archived jobs.

```sh
K='R1 H1 P2 H2 R3 H3 P1 P3 RT HT PT'
V='R1v H1v P2v H2v R3v H3v P1v P3v RTv HTv PTv'
"$PY" corpus.py
"$PY" score.py auto $K
"$PY" maintain.py H3 P1 RT R1 P2 R3 P3
"$PY" finish.py
"$PY" review.py first
"$PY" corpus.py changed
"$PY" score.py later $V
"$PY" maintain.py $V
"$PY" finish.py changed
"$PY" review.py second
```

For a new corpus, pass **all** keys to maintain.py so new misses also receive sessions. Check the independent verdicts, run the native and trace commands and regenerate the summaries. The current scripts assume this study's two-character keys and its frozen task and budgets.
