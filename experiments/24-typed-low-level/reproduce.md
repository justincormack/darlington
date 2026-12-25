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

## Evaluate the recorded searches

Set W as above before any rebuild. After `python3 replay24.py`, run these commands in order. The two additional encoding comparisons in follow.py use the same placements and scoring as the controls. Run measure24.py on an otherwise quiet machine.

```sh
python3 follow.py
python3 certificates.py
python3 measure24.py
python3 results.py
python3 audit24.py --local
```

Without binaries, `python3 audit24.py` checks the frozen environment and archives, recomputes the external expected bytes, resource outcomes, nominal worker addresses, pair schedule, choices and summary tables in memory. It cannot repeat native execution or re-prove archived theorems. Use `python3 certificates.py --check` to check identities and generated proof texts.

Class indices 0–15 pair unique and retained input for encoding, unaudited and audited for compaction. Encoding pairs cover long runs, misleading prefix, singletons, irregular changes, short arrays, cap one, exact chunks and delayed changes. Compaction pairs cover sparse, half, dense, clustered, short, near-total, zero and quarter selectivity. See tasks24.py and Main.in for exact inputs. The external Python checks include wrapping sums, tags and snapshot values. Timing records include checksums through the caller check, with raw nanoseconds by class in data/pairs.json.gz. Ratios divide candidate by the task reference. Empty timing fields are untimed or reference rows. V requires a proof, T allows testing, free ignores only the extra block.

To read an archived solution, replace the key and attempt number below. This prints the original source, including its proof when present.

```sh
python3 -c "from replay24 import trial; print(trial('3C-runs')['attempts'][4]['src'])"
```

## Repeat inside the process

After scoring and with the local replay objects present, use `python3 warm24.py` or inspect with `python3 warm24.py --check`. This generates the separate data/warm.json.gz and data/warm.csv. Ratios use the same pass of the paired reference. Absolute first-class times sum two invocations.

Use `python3 figure.py` with Matplotlib to reproduce timing.svg from the two sets of tables.

## Caller stress and repairs

After the main replay and scoring, execute in this order with the same W. The first command creates the general-path control. The second creates the fresh-array repair and the paired repeat drivers. The last links the caller adapter with the original finalist object.

```sh
python3 callers.py
python3 repair24.py
python3 guard.py
```

Use the same commands with `--check` for the archived data alone. For the guard theorem use the generated directory W/replay/3C-runs-5 containing the finalist, Spec, Bounds and Reservation modules. To repeat the proof there, set LEAN_PATH to the current directory and run the pinned Lean on Guard.lean. The record in data/guard.json.gz includes the proof output. In data/repair.csv the denominator is always the original finalist. In data/guard.csv the ref column identifies the denominator. Extra zero denotes the ordinary caller. Extra 33 means capacity of three times input length plus 33. Column unique and retained refer to the cap-one workloads. These diagnostics do not feed back into training or replace the primary evaluation.

## Audit and local storage

Run `./check.sh` here for a complete archive check, including the post-study comparisons. It does not launch agent sessions. Allow about 6 GiB of scratch space for a full native rebuild. The original host also has a local copy of the replay tree in `.lake/lean24/replay.tar.zst` outside Git. To use those objects for the local binary audit, extract the archive into an empty W with `tar --zstd -xf /path/to/replay.tar.zst -C "$W"` and run `python3 audit24.py --local`. This archive is optional for reproduction from source.
