# Experiment 37 registration

Frozen after the pilot and before worker release. See [plan](../../experiment-37-system-baseline.md), [selection](selection.md) and [common packet](client/TASK.md).

## Contract

Single process, sequential embedded API, warm OS file cache and fresh engine per timed trace. Every trace starts from a restored independently shuffled population of 16,384 u64 keys with 64 or 1,024 byte values. Identical logical starting state within each partition. Pin redb defaults except 8 MiB client cache on open. All commits immediate. No changes to operation values, errors, on-disk compatibility, API, supported inputs, cache settings, durability, compiler options or harness. Release profile with default target, system allocator, Linux ext4 NVMe, CPU 5 (sibling 13). No claim about open-loop service tails, concurrent histories, power loss or files larger than RAM.

Each population has boundary checks for type and missing table errors, abort, an old snapshot across commit, empty values, duplicate and extreme keys, process exit after durable commit with another transaction open and recovery by both executables. Check-mode warm-up compares each lookup, range, returned old value and full ordered starting and reopened state with a BTreeMap. Four disposable faults caught, see data/faults.txt. Each timed run checks final counts and digest against reference as a smoke check. Require successful checks and review of the exact change before acceptance. Upstream baseline commands in redb are cargo test --locked --lib and cargo test --locked --test basic_tests --test abort_tests --test cursor_tests. Rerun for finalists. This is behavioural evidence only.

Point performs 192k random hits and misses, range 4,096 ordered short scans, churn eight cycles of 1,024 growth writes and 3,072 updates/deletes with a 10 ms pause, control two 32-operation commits. The client measures open through final close, including pauses, first close, reopen, count and probe. Growth and mixed marks follow durable commits. No application compaction queue in this mode. Define drained as synchronous close returned, with a 10 s process timeout for scored traces. Check idle deltas for CPU and writes, record outstanding work as unknown below the OS boundary. No background savings inferred. Record Linux process write_bytes per logical inserted key/value or deleted key byte, file length and high water RSS. Read-only requests can still cause metadata writes. CPU uses cumulative process clock including startup, wall begins in main. Identical lightweight phase sampling in both arms. No perf in scoring.

## Partitions and cost gate

| Use | Seed | Independent shuffle histories |
|---|---|---|
| Development |41 or 67|51, 81|
| Evaluation |137093|32591, 47521|
| Confirmation |820763|70117, 88069|
| Future |unreleased|reserve larger-than-cache skew and a client/API change, no generation here|

Pilot on development seed 41 used two separate release builds (identical hashes), one checked warm-up then five paired repetitions per class and population. See data/pilot*.csv and .time. 7.84 serial seconds including preparation, checks, warm-up and restoration, plus 4.64 s clean release build. Duplicate paired CPU ratios on normal classes mostly within 5%, control up to 10%, wall noisier. Allow 20 s per two-population comparison at seven repetitions, 12 checkpoints and four confirmations, plus builds, reviews and nested work. Allow 30 machine-minutes of independent evaluation, 30 for preparation and 15 per worker for machine use. Agent ceilings 3 h setup, 2 h measurement, 30 minutes per worker, 2 h independent assessment, evaluation and reporting including up to 5 minutes for C. Track wall proxies separately from CPU. No screening needed.

## Decisions

Two independent blocks in A1/B1 then B2/A2 release order, same model and packet, exclusive lock on machine work. B additionally gets data/profile.txt (perf user cycles, exclusive, short control particularly noisy). C receives both pilot files with timings and profiles, no editing, ranks independently. No outcome feedback. Freeze each round or 10/20/30 minute deadline, whichever arrives first, up to three, then allow early stop and carry forward the last eligible outcome for unused budget. Rank predictions before profiling. No inference of treatment prevalence from two pairs.

For each class and population take median of seven paired candidate/reference ratios, then arithmetic mean across populations. Use weights and thresholds in TASK.md on these class means. Also require a positive aggregate saving in both populations. All ratios use done, guardrails include wall with pauses. Report uncertainty and order. For hidden failures stop that version and report. Identical source checkpoints may share scoring. Compare nominations with each worker’s best eligible full evaluation including unchanged baseline. Lowest weighted eligible nomination clearing 5% wins provisionally, exact ties by worker ID. Freeze in Git before confirmation. Confirm all nominations independently with the same rules, accept only the provisional choice or fall back. No tuning after disclosure.

For nested replay take the first correct replayable change in checkpoint then A1, B1, B2, A2 order, before evaluation. Use the original and exact changed library at each level and a fresh forecast where possible. Keep diagnostic harnesses separate.
