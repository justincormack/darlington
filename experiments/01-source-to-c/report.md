# Experiment 01 — Lean source to C

## 00. Establishing the measurement boundary

**Aim.** Can we vary just the C optimiser and still run a real Lean function through Lake's normal runtime and harness?

**Reproduce.** From the repository root run `python3 scripts/build.py` on Linux with the pinned Elan toolchain, Python 3 and GNU binutils. `lake build` alone builds the small list sum. The script creates an independent Lake tree, captures the actual compiler arguments and link response file, then regenerates C directly using Lake's module setup. See [recorded output](raw/smoke.txt) for paths, commands, hardware and versions. C, IR, Clang driver traces, objects and disassembly regenerate under `.lake/experiment/smoke/`.

**Results.** On logical CPU 4 of an AMD Ryzen 7 255, Lean 4.37.1 took 123 ms to elaborate the candidate and emit its artefacts. The C matched Lake's byte for byte. With bundled Clang 23.1.3 targeting generic x86-64, O1 and O3 took 41 and 43 ms to compile and 164 and 157 ms to link. The clean Lake build took 739 ms. These are single observations for sizing the experiment.

Lake selected O3, `-DNDEBUG` and `-DLEAN_EXPORTING`. The manual build keeps those defines and adds explicit `-fno-lto`. The assembly contains a traversal in `darlington_kernel`. The harness calls that symbol between two monotonic clock reads. Lake and both manual builds returned checksum 12757238777857 on 23 lists of length 256 including three warmups, with the same post-call input checksum.

**Conclusion.** We can isolate C compilation. Linking alone took several times as long, so a cheaper C compile might have a small effect on rebuilds. Measure the stages independently. Use the same exported, owning interface throughout to keep input disposal inside the call even for borrowed folds.
