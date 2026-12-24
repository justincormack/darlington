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

## Diagnose and make the selection

```bash
python3 sample13.py A
python3 profile13.py gen B A
python3 profile13.py train B A ordinary 64000 6 111
python3 sample13.py B
python3 build13.py M patches/counts
python3 build13.py N patches/nodelay
python3 build13.py H patches/keep
python3 development.py
bash experiments.sh
python3 ack.py A B N H C
for a in C N H A; do python3 record13.py integration "$a" 128000 6 204 shift; done
python3 profile13.py gen P N
python3 profile13.py train P N ordinary 64000 6 111
python3 build13.py MH patches/keep patches/keep-counts
bash next.sh
```

The preliminary directory contains a first version of the two-send
diagnostic with the same 250 µs separation. The final diagnostic adds
single-write pairs and receiver options.
