# Reproduction on Debian x86-64

Run from this directory. Use the [recorded environment](data/environment.txt),
NumPy, perf, ss, Rust with llvm-tools-preview, a C toolchain and CMake.
Setup downloads the pinned checkout and locked dependencies. Everything
else runs locally under ../../.lake/rust13. Keep its private ports free.
Use a fresh working directory for a new series.

```bash
export W=$(realpath ../../.lake)/rust13 OPENBLAS_NUM_THREADS=1
bash setup.sh
rustc +1.99.1 -O --edition 2021 replay.rs -o "$W/replay"
bash environment.sh
python3 build13.py A
python3 tests13.py A
python3 fixtures.py A
python3 run13.py A/ordinary/{96000,128000}/4 A/large/{96000,128000,160000,192000}/4 A/ordinary/{192000,224000,256000}/4
```

Each calibration argument gives binary, mix, requests/s and client
threads. The discarded sender can be reconstructed by applying
patches/pilot.patch to a copy of replay.rs. The data/pilot filenames
give its completed probes. The final client is used from here on.
