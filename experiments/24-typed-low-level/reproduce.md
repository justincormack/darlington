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
