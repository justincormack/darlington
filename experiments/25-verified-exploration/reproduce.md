# Reproducing Experiment 25

Run from this directory in the checkout containing the pinned lean-toolchain.
The recorded environment was Linux x86-64, AMD Ryzen 7 255, Lean 4.37.1
(6be762c4573d467cf3159beda61a8e74cc269a36), leanc -O3, system cc -O3 for the
driver, Python 3, GNU nm, objdump and taskset. The figure needs matplotlib.
There is no Lake project dependency to build. The helper modules import the
Experiment 23 session utilities and the Experiment 21 checker template.
Encoding also reads the Experiment 24 archive.

## Check the committed evidence

```sh
python3 audit.py
python3 audit.py --clean
```

The second command also generates all definitions and proofs in a fresh
directory, checks the external theorem and permitted axioms, links the
executable, compares recorded SHA-256 identities and the reachable graphs,
runs 300 edge calls per worker including the starter, and exercises negative
controls. Binary identity is an assertion about this toolchain and linker.
An environment change can fail it even when the specification still holds.
The edge digests in older records include measured times. Only successful
exit of the new full-output oracle is required for those calls.

To regenerate summaries without searches or new timings use the following.
They overwrite the corresponding summaries. Use a disposable checkout for
any new timings. The archive uses gzip-compressed JSON, with plain CSV
tables for reading. For example the following prints the checked bindings
and rebuilds the tables and chart.

```sh
python3 -c 'from common import *; print(read(DATA/"cert-all.json.gz")["proof"])'
python3 results25.py
python3 landscape.py
python3 evidence.py
python3 budget.py
python3 plot.py
```

The [manifest](data/manifest.csv) joins array index, grammar, exact definition,
theorem, export, graph, size and sample slots. Entries 0–199 belong to U.
Entry 200 is the starter. In training, native and sweep rows the raw fields
are round, job index, entry, total nanoseconds, returned capacity and number
of calls returning the original backing address. Round -1 is warmup. The
address field is only a proxy. In encoding the last field is record count.
A slot probe row gives total backing slots requested, detach calls, growth
calls, then entry, time, returned capacity and address matches. The separate
instrumented binary uses the same generated sources with reservation sites
intercepted and link wrappers for push and nonlinear copying. The main
timings use ordinary runtime calls.

Each archived agent record contains the issued instructions, command outputs,
watched sources, timestamps, usage when available and individual attempts.
Session identifiers are hashed. A timeout preserves already recorded attempts.
The matched proof histories and successful B submissions have separate
checked archives. The external checker imports freshly elaborated modules,
requires Goal from Spec and worker and answer from the designated modules,
checks the exact theorem type and allows only propext, Classical.choice and
Quot.sound. A and extension sessions use the original two-root checker.
Imported helpers are trusted from the supplied packet. These are ordinary
Lean checks under the study rules, without an adversarial sandbox guarantee.

## Rebuild outside the search

The following leaves the standalone sources, oleans, executable and symbol
information under the ignored .lake/e25/manual directory.

```sh
python3 - <<'PY'
from universe import *
d = WORK / "manual"
engine(d)
library(d)
print(compile_src(d, source(U), [*map(name, U), "starter"]))
print(certify(d, U)[-7:])
print(bench(d, [(193, 111, 8193, 1, 1, 1, 4)]))
PY
```

The input line specifies export index, seed, length, reset pattern, retain
input, reserve 4x capacity and repetition count. Patterns 0–5 are none,
rare, random half, clustered, all and boundary resets. The C driver builds
boxed arrays, passes ownership into the exported three-argument Lean wrapper
with an erased equality proof and checks outputs and snapshots after timing.
Only equal-length arrays are constructed.

## Inspecting lowering

After the manual build use the following to locate the original hot code.

```sh
cd ../../.lake/e25/manual
export LEAN_PATH=.
lean -j1 -Dtrace.compiler.ir.result=true -c Traced.c Solution.lean > ir.log
cmp Solution.c Traced.c
grep -A14 'def wpostskip1._redArg (' ir.log
grep -n 'v_skip_24249_' Solution.c
nm -S bench > symbols
objdump -d --no-show-raw-insn -Mintel --disassemble=l_go___at___00wpostwrite1_spec__0___redArg bench
```

Specialisation probes are built in special, split and literal. Compare
the recursive functions in Solution.c for wpostskip1 with the original
wpostwrite1 shared helper. Check for a byte argument, a repeated
lean_nat_dec_lt, or a dedicated fast loop. The scripts keep these alternatives
out of scored U. The first pilot's padding was discarded. The later placement
test requires four distinct entry offsets modulo 64 and identical graphs.

## Repeating the study

The following describes the dependencies. Each stage writes into data.
Use a fresh disposable copy with empty working directories and preserve the
existing records separately. Native runs expect cores 0–7 with siblings 8–15.
Keep those cores idle. Session commands incur inference cost and require
authorised local Codex CLI access. The recorded CLI version was 0.177.3.
No new sessions are required for either audit command.

1. Use the archived calibration or run agents.py for a new unrestricted
   session. The expanded family was hand-adapted from that particular
   agent. Use the archived source to replay its pilot. Run pilot.py then
   `python3 -c 'from pilot import second; second()'`. Initial builds use
   the pre-expansion portions of Engine and Family. The clean second pilot
   is the build comparison.
2. Run universe.py, fingerprint.py and campaign.py in order. These produce
   the batch binary, checker records, graph controls, cohort and sequential
   training streams. The full working binary stays local. The archives
   retain its reproducible inputs, hash, addresses and graph summaries.
3. For new sessions run individual.py and live.py. For archived sessions
   retain proofI, proofT, A1–A3 and B1–B3. Run costs.py and
   `python3 -c 'from costs import checked; checked("proofI"); checked("proofT")'`.
   B sees the current top six eligible training choices only. C and D use
   deterministic selection. Agent timing and model responses cannot be
   reproduced exactly.
4. Run evaluation.py and replay.py, then results25.py. These perform
   independent reserve and confirmation runs and source replay. Files
   A1-4-native and similar refer to zero-based recorded trial positions.
   Run resource_replay.py, paired.py, sensitivity25.py and prune.py for the secondary checks.
   Run encoding.py for the smaller case.
5. Run extension.py and transfer25.py only for **new** agent sessions.
   For archived extension trials use
   `python3 -c 'from extension import extensions; extensions()'` against
   their original training and nomination records. Run specialize.py and
   literal.py for the compiler diagnostics. Regenerate the summaries above.

The archive check expects the original assignments, graph counts and
outcomes. Do not apply those assertions as acceptance criteria to an
independent replication. A different workload or toolchain warrants new
threshold and pilot decisions.
