# Reproduction on Debian x86-64

## Check the committed results

From this directory, run `python3 audit13.py` with Python 3.11+ and
NumPy. No build or service is needed. It checks build, test and profile
records, frozen schedules and identities, histogram counts and deadlines,
then regenerates the comparison, repeat and capacity tables in a temporary
directory and compares them byte for byte. It uses saved whole-run
percentiles for the unbinned data. Only on the original measurement
checkout, add `--local` to verify the retained client, release and
training binaries and profile files against their hashes.

## Run a fresh experiment

Use the [recorded environment](data/environment.txt),
NumPy, perf, ss, Rust with llvm-tools-preview, a C toolchain and CMake.
Setup downloads the pinned checkout and locked dependencies. Everything
else runs locally under ../../.lake/rust13. Keep its private ports free.
Use a fresh checkout for a new series because the scripts write into data/.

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

## Latency and workload history

Use the recorded client, host and ports. Allow several dozen minutes
for serial trials. No builds should run while collecting them.
The freeze commands are for new experiments. Omit them to audit the
committed files. The manifests tie a new trial to its driver, server,
configuration and runner. Existing complete trials are reused only
after checking hashes.

```bash
rustc +1.99.1 -O --edition 2021 --test schedule_tests.rs -o "$W/check"
"$W/check"
python3 inspect13.py A B N P
python3 campaign.py freeze steady history long
python3 campaign.py run steady history long
python3 score13.py steady history long
```

Each group has compressed server observations and a NumPy archive
per trial. The latter contains the inclusive latency bin upper edges
in ns and counts by arrival second, class (small, large, miss, set)
and bin. The JSON includes whole-run quantiles from unbinned times,
send lag, duration past the nominal end, the number of arrivals in
each second still waiting at its end, and the maximum per-client-thread
queue depth observed when reading replies. Samples start before warm-up,
then occur after warm-up, each scored second, halfway through a one-second
idle period and after final readback and disconnection. A separate
admin connection stays open throughout. Latencies in result tables
are µs unless indicated. CPU time comes from Linux thread schedstat.

For the longer PGO follow-up run `python3 duration.py freeze`, then
`python3 duration.py run` and `python3 score13.py duration`.

## Shifted training and capacity diagnostics

```bash
bash refresh.sh
python3 campaign.py freeze refresh
python3 campaign.py run refresh
python3 score13.py refresh
python3 capacity.py
python3 capacity_score.py
```

Refresh uses the exact original training executables, overriding
LLVM_PROFILE_FILE for each new run. The raw directories must be
empty. Do not run server trials concurrently. Capacity probes have
different seeds and increase the offered rate in steps. They are
diagnostics outside the nine paired trials.

Run `python3 order13.py` and `python3 windows.py` after scoring
history. The heatmap uses small-hit p99 only. Histograms give inclusive
upper bounds on class and phase quantiles. Whole-run quantiles use
NumPy percentiles on nanosecond values before compression.

For an interrupted comparison `python3 resume13.py long` checks for low
host pressure and absence of the concurrent test job before launching
each missing trial. It reuses completed records after verifying the
manifest. Save any aborted run's partial client counters separately.
The two timed-out attempts are retained in data/long/aborted.txt.

`python3 repeat13.py` collected two extra runs after a latency
outlier and contention during the long comparison. The runner waits
for CPU and memory pressure to subside and checks that the competing
test workload has exited. Use `python3 repeat13.py --analyse` for
their score alone.
