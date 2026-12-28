# Reproducing the scored observations

For the subsequent [native Arm64 confirmation](../native/README.md), first reproduce the original observations below.

Use a disposable checkout on the registered host. Scripts below regenerate tracked results. Preserve the originals before comparing runs. Run from the experiment directory with the [35 Python environment](../../35-verified-low-level-evolution/tools.md), both Rust standard libraries, LLVM 19, the native and Arm64 GCC toolchains, QEMU user mode with cross sysroot and the project's Lean pin. [Versions](../fixed/raw/tools.txt) and [IR tools](../ir/diagnostic/results/versions.txt) identify these dependencies.

```bash
set -e
cargo build --locked --manifest-path ir/clif/Cargo.toml
p=../../.lake/e35env/bin/python
python3 bench/identities.py
bash pilot/build.sh > /dev/null
bash map/build.sh
(cd proof && lean -DwarningAsError=true -o Model.olean Model.lean &&
  LEAN_PATH=. lean -DwarningAsError=true Live.lean)
lean transfer/R/Fact.lean
lean transfer/M/Fact.lean
for group in early late fresh transfer; do bash bench/evaluate.sh "$group"; done
bash bench/controls.sh
"$p" bench/operands.py > results/operands.log
"$p" bench/reserve.py time late > results/repeatLate.csv
"$p" bench/quiet.py late > results/quiet.csv
python3 bench/tables.py repeatLate quiet
python3 bench/ledger.py
python3 bench/coverage.py early late fresh transfer
"$p" review/compare.py
```

The [identity check](identities.log) builds into temporary directories and compares with the retained data before any regeneration. All 142 link records reproduced. All 1,620 native samples including duplicates and repeats matched their recorded executable, seed and layout keys.

For fixed-width ports, mapping recovery, diagnostics and the independent review see [fixed](../fixed/report.md), [map](../map/report.md), [IR](../ir/README.md) and [audit](../review.md). The [staging script](../bench/controls.sh) supplies ignored author build paths from the early reserve builds and checks the original hashes, including the saved C control. Use it in a clean checkout in place of calling repair/run.sh directly. The [pre-freeze regression](../pilot/segment_control.py) runs in that replay against the second verifier. Run both pilot/faults.py and pilot/segment_control.py from pilot for the frozen verifier. The fixed suite uses a separate checker.

## How to read the files

* Each JSONL row records an independent build with ordered relative source paths, SHA-256s of each source and worker object, generation commands by tool name, child wall and CPU seconds, and two exact ELF identities. [trial.py](../bench/trial.py) specifies flags, adapter level, linker order and emulation. Each link records public symbol addresses and lengths, status and test time, step bytes and original path verdict. The matching .replay row identifies the second map and verdict. [Coverage](coverage.tsv) joins these. Path count 0 means unresolved. API_B counts only named symbols collected by the runner. It can omit internal routines. Link time includes common C compilation, padding and both links. Solver and test seconds are wall intervals. The updated driver’s reference identities match [calibration](../bench/calibration.log).
* [Early](early.tsv) includes base releases, retained alternatives, matched seed changes and reference. [Late](late.tsv) includes both shift attempts, active representation, both local schedules, all caller trials, repeats and prior controls. dualLocal repeats the identical dual checkpoint for direct comparison in the late blocks. For the first change single is AMD64 and dual is both. For the caller control and repeat1 are single, final and repeat are dual. prior is a fresh dual session with earlier steps. [Fresh](fresh.jsonl) checks new bodies after verifier freeze. [Transfer](transfer.tsv) includes two controls, the original pilot baselines and ten independent trials.
* CSV rows are the raw native observations. Tags identify the ELF in the same group's JSONL by digest and pad. dup repeats ref. All rows use 190 batches after eight warmups per class. The [driver notes](../bench/oracle.md) specify calls per batch. Seeds 360701–9 and both placements define paired blocks, shuffled in [reserve.py](../bench/reserve.py). The class tables give the median of nine time ratios and median absolute deviation in ratio units. Error and kernel are diagnostic. The host was an AMD Ryzen 7 255 with Linux amd-pstate-epp, powersave governor, no fixed clock, warm buffers and no cache flush. CPU 6 was pinned. Sibling CPU 14 was monitored by busy ticks in /proc/stat around each invocation. A zero difference has tick granularity. The independent oracle always used seed 360800.
* Early, late and transfer had 2, 44 and 0 recorded busy ticks respectively. [Unfiltered late repeat](repeatLate.tsv) had 48. [Quiet repeat](quiet.tsv) uses the same binaries, order and requests, with an explicit retry on any tick. [Rejected samples](lateBusy.csv) contains just the header. No replacement of primary results. Duplicate control medians stayed within 2% of unity across the primary classes.
* The [session ledger](sessions.tsv) is derived from epoch timestamps, including unsuccessful attempts within each task. Author trial outputs and disassemblies remain under the matching task directory. Cost columns in [coverage](coverage.tsv) measure independent evaluation, separate from those sessions. Repeated rows and placements are correlated. Distinct binary hashes need not imply different workers.
