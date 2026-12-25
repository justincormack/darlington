# Reproducing Experiment 24

Use this directory in a disposable checkout on the pinned x86-64 Lean 4.37.1 toolchain with Python 3.13, leanc and GNU binutils. Keep Experiments 21–23 available. The scripts reuse their proof checker and archives. Set a new scratch directory and leave CPU 4 and its sibling 12 quiet during timings. Commands without a check flag that collect measurements replace the corresponding data.

```sh
export W=$(mktemp -d)
python3 baseline.py --check
python3 baseline.py
```

The first command reads the archived measurements. The second rebuilds and reruns the alias, reservation and order controls without modifying the earlier experiments. Only run after reviewing the archived sources.

After baseline.py has created W/mechanism, use the following commands. The control check alone reads committed records and needs no builds.

```sh
lean Bounds.lean
python3 controls.py
python3 controls.py --check
for sym in lean_array_push lean_copy_expand_array lean_copy_expand_array_nonlinear l_Array_shrink___redArg
do
  objdump -d --disassemble="$sym" "$W/mechanism/late/bench"
done
```

Inspect the capacity and size loads at offsets 16 and 8 respectively, the shared push comparison with doubled size and the expansion arithmetic. Check lean_array_uset, lean_array_pop and lean_ensure_exclusive_array in the pinned include/lean/lean.h. The library and header hashes are in data/controls.json. Check Array.emptyWithCapacity_eq in Init/Data/Array/Basic.lean for the source-level erasure.

Recreate the starter files, build the eight changed reference implementations with the external Lean check, then compare probes. Build suffixes 0–3 follow report table order within each task.

```sh
python3 prepare.py
python3 examples.py
python3 boundary.py
python3 boundary.py --check
```

Compare l_target and l_loop___redArg in W/compact0 through W/compact3, especially reference increments before l_work and l_store___redArg. The old probe injects a direct counter only in Solution.c. The link probe observes shared push and nonexclusive copy calls from other objects too.

Inspect the unscored sessions under data/pilot. Run `python3 calibration.py --check` for archived retries, or `python3 calibration.py` to repeat the affected submissions after reviewing them. The pilot originally used meter.py from the commit before the freeze. Its only change accepts the reduced-arity target symbol.

New trials incur inference costs. In a disposable checkout, move data/trials outside the repository first. Run `python3 launch24.py run` with codex-cli 0.177.3 and the frozen CPU topology. The launcher checks the manifest and skips existing sessions. For new pilots, move data/pilot first and use `python3 launch24.py pilot`. Freeze only a new study with `python3 launch24.py freeze`. A replay cannot reproduce service state or model responses.

The independent evaluator uses the CLI archives as data. Treat commands and submitted text as untrusted. Review sources before executing. To rebuild from scratch, move data/replay and data/placements aside in the disposable checkout before running `python3 replay24.py`. Otherwise the evaluator skips completed archives. Pass `controls`, `1`, `2` or `3` to rebuild selected groups. All timing runs require local linked files under W/replay.
