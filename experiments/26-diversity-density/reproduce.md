# Experiment 26 | Reproduction

Run from this directory in the original checkout, with the repository's
pinned Rust, Python 3, GNU binutils, taskset and Matplotlib. The raw data
archives are ordinary gzipped JSON. Times come from a Ryzen 7 255 running
Linux on 26 December 2026. This code assumes physical CPUs 0–3 with
siblings 8–11. Check the topology before using another host. The adjacent
representation study used cores 4–7. The raw commands preserve compiler
options and CPU bindings. See [environment.txt](environment.txt) for versions.
Native artefacts are disposable under the repository's .lake/e26 directory.

## Reproduce the decisions and tables

These commands require neither inference nor recompilation. Use a fresh
checkout or copy if you want to preserve any edits to generated files.

```sh
python3 archive.py extract
python3 nominate.py
python3 analysis.py
python3 audit.py
python3 visuals.py
```

The first command unpacks the per-source records under data. The unpacker
refuses to overwrite different measurements. The selection microtimings in
data/selection.json are reused. The nomination script consumes public
measurements exclusively. The analysis script reads independent outcomes.
The audit cross-checks session IDs, unmodified packet inputs, candidate
identities, build and test coverage, portfolio hashes and budget cutoffs.

| File under data | Unit of observation |
| --- | --- |
| seeds-*.json.gz | Independent seed author, prompt, source and usage |
| pilot.json.gz | Calibration builds and raw request samples |
| live/*.json.gz | One ephemeral session including source snapshots, commands, failures and usage when available |
| portfolios.json.gz | Fork inputs, first eligible submission, assigned strategy and public time |
| builds.json.gz | Per-source and compiler level records with driver builds, checks, quick and long samples as applicable |
| sweeps.csv | Whole fixed matched generator stream, in order |
| matched.csv and landscape.csv | Public nomination and external result by family, representative, route and horizon |
| choices.json.gz and nominations.csv | Public eligibility traces and one decision per block, policy and cutoff |
| frozen.json.gz | Distinct externally assessed sources, keyed by task and 20 hex characters of SHA-256 |
| eval.json.gz and times.csv | Independent tests, memory probe, confirmation and reserve times per source and regime |
| delivery.csv | Scored nominations with the independent reference |
| fidelity.json.gz | Screening results by pool, workload, screen, route and shortlist length |
| pair-*.json.gz and pairs.csv | Interleaved repetitions and address controls |
| replay.json.gz | Public binary hash to independent rebuild, reachable code fingerprint when identical |
| sessions.csv | Inference and partial tool costs by session |

Times for builds and budgets are seconds. Raw request times, public scores
and phase measurements are nanoseconds. Heap, text and reachable code sizes
are bytes. Raw timing rows have class, repetition, elapsed ns, with
repetition 0 excluded. Probe rows have class, peak live heap growth, index
ns and mean batch ns. Probe times have allocator instrumentation and exclude
teardown. They need not sum to the primary elapsed time. Public attempts
are zero-based within their session, including failed builds. A nonzero
termination status need not invalidate a prior recorded result.
The supplied code and shell commands are research artefacts. Inspect them
before running. Do not execute the archived command transcripts.

## Rebuild the native comparisons

To repeat only external evaluation on the original frozen nominations, start
with an empty ignored data/eval directory and keep data/frozen.json.gz.
Run evaluate.py and then pairs.py. The latter needs the binaries left by
the former. Use a new worktree for new measurements. Build identity checks
assume an unchanged compiler and host. For live code fingerprints, replay.py
compiles archived source with the original public driver, checks the exact
linked binary hash, and analyses the matching binaries. controls.py compares
a comment-only source change and a modified helper. The fingerprint is an
x86-64 diagnostic. It follows direct targets and resolvable relative
relocations from worker, retains constants, and records boundaries and
unresolved transfers. It can miss shared library logic, indirect targets
and some constant references. It is neither a semantic equivalence proof
nor an exact count of independent strategies.

## Run a new campaign

This requires authenticated Codex CLI sessions, new inference and manual
classification. Use a separate checkout with a fresh data directory and
an empty .lake/e26. The CLI version, prompts, clock limits, hashes, costs
and outputs in the records describe the original runs. Default model
availability, scheduling and stochastic choices may differ. No privileged
isolation is claimed. Participants were instructed to use only their own
temporary packet. The environment omits the experiment path variables.

1. Run python3 common.py and python3 pilot.py. Reassess the pilot and
   freeze the scored protocol before continuing. The matched seed archive
   requires one source per prescribed family.
2. Run python3 live.py match discovery A,X. The scheduler uses shuffled
   waves of at most four, with one physical core assigned per session.
3. Run python3 scored.py for the matched matrix, which includes the common
   starter scores. In the original study 38 starter and control jobs ran
   during the two-session discovery wave on the two otherwise idle cores.
   The rest of the matrix ran with portfolio.py train after the live trials.
4. Review the new discovery sources and replace labels in portfolio.py in
   first-success order. Freeze via python3 portfolio.py. Then use
   python3 live.py local,open and python3 portfolio.py train.
5. Adjudicate local strategy membership in decisions.py before looking at
   any independent timing. Run python3 nominate.py and freeze the decisions.
6. Run python3 evaluate.py, python3 pairs.py, python3 reuse.py, python3 controls.py and
   python3 replay.py. Pack with python3 archive.py pack. Analyse, audit
   and plot as above. Retain any errors and adapt the reporting code if
   the new cohort contains missing or failed outcomes.

The fixed generator uses the original syntax in tune.py. Reformatting a
candidate or changing the harness can change the generated sweep, hash,
placement or timing. The repeated builds are fresh rustc invocations on
a warm installation, with the harness always at O3. There is no incremental
or cold filesystem cache experiment.

The 16 and 48 byte placements in pairs.py use an unreachable NOP prefix
ordered before ordinary text. The earlier 4 and 36 byte linker notes
are retained as negative controls. After pairs.py, run python3 stable.py
to repeat the final interleaved single-core diagnostic. It requires the
original external builds and the two shifted copies. That diagnostic and
the separate 128-batch reuse probe never enter nomination. Phase charges
in the records do not include offline replay or later fingerprint repairs.
The per-build compiler archive at 63317dc predates the correction for
operand widths. Its score fields and executable hashes are unchanged.
