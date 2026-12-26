# Replaying Experiment 30

Work from `experiments/30-machine-code-correspondence/` on the same Linux x86-64-v3 toolchain. Use Python 3.13 with assertions, Capstone 5.0.7, pyelftools 0.32, Lean 4.37.1, rustc 1.99.1 with LLVM tools, GCC 14.2, binutils 2.44 and GDB 16.3. See [native reproduction](cases/report.md) and [controls](faults/report.md). Scratch files live under `.lake/e30`. No inference is needed for replay. The scripts execute the archived experimental code. Run on a development host. The caller tests deliberately exercise erroneous workers in child processes.

## Independent inputs and checks

```sh
set -e
ulimit -c 0
(cd cases && python3 corpus.py)
(cd roles && python3 hints.py)
python3 tables.py
(cd cases && python3 traces.py)
(cd faults && python3 make.py && python3 witness.py archive)
(cd roles && python3 review.py)
```

For live debugger replay, also run `(cd cases && python3 traces.py fresh)` and `(cd faults && python3 witness.py)`. The host must permit debugging local children. The table script generates a Lean module in scratch, including the original E1 argument and two concrete specialisations of [Iteration.lean](Iteration.lean). The evaluator in [roles](roles/review.md) uses independent decoding and operand rules.

## Inspect a checker

The compressed JSON archives include the exact source, prompt, packet identities, commands that completed, elapsed time, child CPU and available token usage. A killed session may lack final output and usage. The initial author has suffix 0. The three repair windows have suffixes 1 through 3. Each repair inherits the preceding source. The ABI extension takes a separate copy of the final version. For example, print D1's initial checker and inspect its evaluations with the following commands.

```sh
python3 inspect_run.py D1 0
python3 inspect_run.py D1 0 --receipt packed.0
python3 inspect_run.py D1 0 --notes
```

The registration includes hashes of every original and hint. Read the final blind and assisted results in `data/audit`. Each batch starts a separate Python process. The anonymous paths are positions in the batch. The per-case timer excludes module import and process startup. Batch wall and CPU include process execution. Each receipt binds checker text, executable, supplied hint or absence of one, and actual decision and evidence. A second digest binds source and build provenance, mapping, mathematical evidence and checked operand record. Identity checks require trusted storage.

## Archived comparison

After restoring the inputs above, regenerate the decisions and verify the stored tables with the following commands. The checks in `bindings.py` include stale code, hint and version controls. The cached timing assumes the in-memory checker identity, premises and earlier verdicts are trusted. It rereads each executable, reads the hint when applicable and verifies the receipt. The CLI reviews remain empirical observations. Use the recorded adjudication to repeat the analysis.

```sh
set -e
for s in 0 1 2 audit
do
    python3 evaluate.py "$s"
done
python3 bindings.py
python3 role_audit.py
python3 cache.py
python3 rescue.py
lean Counter.lean
python3 surrounding.py
python3 locator.py
python3 adjudicate.py
python3 summarize.py
MPLBACKEND=Agg python3 plot.py
```

The last command requires Matplotlib. Timing reruns need not reproduce the original elapsed durations. The locator diagnostic builds on the separately exposed evaluator and has its own [protocol](locator.md).

## Repeat the authoring study

This part launches fresh CLI sessions and incurs inference costs. Use a separate checkout with the prior experiment archives in place. Ensure cores 0–5 are available. Rebuild the public inputs, then move the original `data` directory aside and create an empty one in the disposable checkout. Use `python3 pilot.py`, `python3 study.py freeze` and `python3 tables.py write`. Compare the input identities against the archived registration before starting. Use the registered Codex CLI and the inherited [session protocol](../23-property-discovery/session.py). Sessions are ephemeral working directories with explicit visibility instructions. Isolation is procedural.

```sh
set -e
python3 study.py 0
for s in 0 1 2
do
    python3 evaluate.py "$s" write
    python3 study.py "$((s + 1))"
done
python3 evaluate.py audit write
python3 reviewers.py
python3 extension.py
python3 surrounding.py write
python3 bindings.py write
python3 cache.py write
python3 role_audit.py
```

The original schedule let a matched pair advance after both finished a stage. It froze all final versions before held-out evaluation, ran the extension concurrently and let each sequence enter review after its own replays. The serial commands above enforce the same information boundaries with different contention. Do not assume identical agent decisions or timings. Preserve new reviews and adjudicate any disputes before generating the new summaries. The recorded adjudication and role spellings apply only to these authors. Update those for new review findings before running `python3 adjudicate.py write`, `python3 summarize.py write` and `python3 plot.py`.
