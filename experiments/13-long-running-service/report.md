# Experiment 13 — What survives the next request?

[Plan](../../experiment-13-long-running-service.md) · [Decision log](NOTES.md) · [Host](data/environment.txt) · [Reproduce or audit](reproduce.md)

**The length of the observation changed the answer.** At 128,000
requests/s, the original Pelikan server and the TCP_NODELAY variant
both gave about 17 µs median p99 in nine short trials. On a 90-second
trace the original entered a sustained slow state. It happened again
after 42 seconds on a quieter host. In that repeat p99 was 264 µs,
against 17 µs with TCP_NODELAY on the same schedule. The latter used
19% more server CPU per request. It also fell behind at higher loads.

Keeping larger reply buffers eliminated repeated growth but held
an extra 1.5 MiB across 32 idle connections without a clear latency
benefit. [Request order](windows.svg) mattered even at equal counts
and bytes. Retraining the compiler on bursts gave no consistent gain.

## 13.1 — Establish an open-loop baseline

**Aim.** Measure a cache service with live connections, persistent data
and a client clock that keeps running through stalls. Find load levels
where the service completes the offered work and the client can measure
the tail. Start with unmodified [Pelikan Segcache](https://github.com/pelikan-io/pelikan/tree/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8).
[Build A](data/build-A.json) uses Cargo release, fat LTO, one codegen
unit, system allocation, Rust 1.99.1 and a locked dependency tree.

### What one observation includes

[Configuration](service.toml) · [Driver](replay.rs) · [Runner](run13.py)

Use TCP on loopback, 32 persistent connections, a 512 MiB heap, one
worker on CPU 4, other service threads on 7, clients on 1, 2, 3 and 5.
No client shares the worker's physical core. Check the two loopback
listeners on every launch. Start a fresh service, preload on another
connection, connect the clients and warm for one second at the offered
rate on ordinary traffic. Send one request every 1/rate seconds in
round-robin order, with no pause for a previous response. Cap outstanding
work at 128 per socket. Keep the intended timestamp even when delayed.

The client generates a seeded shuffle per connection per 100 operations.
Ordinary blocks have 79 immutable small hits, one large hit, five
mutable hits, ten misses and five overwrites. Large blocks substitute
19 more large hits for small hits. Shared sets contain 2,048 × 256 B and
128 × 32 KiB. Each connection has a separate mutable key cycling through
256 versions. Every request uses its precomputed expected bytes, including
flags and terminators. Verify all replies incrementally, then read back
all mutable keys. A mismatch, unexpected EOF, one-second timeout,
eviction or expiration invalidates a run. Include the final drain.
No expiration or eviction was observed. The exposed get_key_hit,
get_key_miss and set_stored fields stayed zero even on successful traffic.
Use client observations for counts.

The [upstream tests](data/test-A.json) passed 47 tests plus one-worker
and eight-worker integrations. [Test setup](tests13.py) changes their
default listener addresses and ports in a separate checkout. The
[release fixtures](fixtures.py) also exercised one and two workers,
binary values, fragmented commands, duplicate keys, pipelining, growth
boundaries, a slow reader, an overwrite behind queued replies and
reconnection. These are behavioural checks on this host.

### Locate the knee

Each [calibration](data/) file contains a three-second sample plus
warm-up, seed 101. Latencies run from intended arrival to receipt of
the complete reply. Send lag ends just before the socket write. Values
below are in µs. CPU is aggregate server thread runtime per offered
request inside the window. Inspect the drain before interpreting it.

| Mix | Offered/s | p50 | p99 | Send lag p99 | CPU µs | Max pending per client thread |
|---|---:|---:|---:|---:|---:|---:|
| large | 96,000 | 11.5 | 19.6 | 0.06 | 8.22 | 2 |
| large | 128,000 | 261.6 | 265.2 | 3.37 | 5.03 | 10 |
| large | 160,000 | 211.6 | 215.0 | 3.37 | 4.64 | 11 |
| large | 192,000 | 178.1 | 9011.0 | 3.38 | 4.30 | 696 |
| ordinary | 96,000 | 11.6 | 347.2 | 3.28 | 6.84 | 9 |
| ordinary | 128,000 | 11.1 | 17.5 | 0.06 | 6.85 | 3 |
| ordinary | 192,000 | 177.8 | 181.7 | 3.39 | 3.82 | 16 |
| ordinary | 224,000 | 154.3 | 157.8 | 3.39 | 3.45 | 21 |
| ordinary | 256,000 | 137.5 | 22208.0 | 7745.36 | 3.48 | 1001 |

The [first sender](patches/pilot.patch) processed at most one overdue
send between read sweeps. At 160k large requests/s two threads fell
545 ms behind at p99. At 192k ordinary/s both timed out in warm-up
plus scoring. Out of 768,000 scheduled, 521,622 writes and 521,588
complete responses were recorded before abort. Exclude that run from
capacity estimates. [Pilot rows](data/pilot/) show four threads restored
headroom. The final sender issues all due requests before the next sweep.

With four threads, 160k large and 224k ordinary sustained the load with
only a few dozen outstanding at the stop. At the next steps p99 exceeded
9 ms and 22 ms respectively. These are coarse bounds. Use 48k and 128k
(30% and 80% of the lower measured rate), a 1 ms deadline, plus separate
capacity diagnostics. The 256k ordinary result includes substantial
client delay. The finite sweep cannot identify maximum server capacity.

**Change of direction.** At 128k the large mix sometimes waited about
250 µs, the spacing of requests on one socket. At 160k the wait was
about 200 µs. The final drain often took another 40–47 ms. Test the
server's socket policy before trying to eliminate response objects.
Look for distinct latency modes and keep full histograms. A single
baseline run could easily mislead us.

## 13.2 — Identify a delay and price buffer reuse

**Aim.** Test whether the tail needs a socket change, a buffer change
or neither. Limit work to one implementation per opportunity and
one integration. No changes to the storage algorithm.

[Worker samples](sample13.py) at 128k/s used a separate perf recording
on each mix, including warm-up and preload. Of 81,218 ordinary samples
on [A](data/sample-A-ordinary.json), 70% were kernel samples. On
[large replies](data/sample-A-large.json) 70% of 76,489 samples were
in the kernel. Page clearing and the libc memmove symbol accounted
for 5.1% and 3.5% of total samples respectively. The corresponding
PGO [ordinary](data/sample-B-ordinary.json) and [large](data/sample-B-large.json)
runs gave 70% and 70% kernel shares. These percentages describe
on-CPU time. An ACK wait can delay a request while using very little
CPU. We left the owned GET values in place. Removing those copies
would complicate the snapshot boundary and could only address part
of the measured work.

### Two separate decisions

- [N](patches/nodelay.patch) tries TCP_NODELAY once on each data socket
  at accept. A failed option preserves the original behaviour. This
  affects packet scheduling, with a risk of extra small sends and CPU
  work. The application still composes and flushes replies in order.
- [H](patches/keep.patch) retains the output allocation after draining
  if capacity is at most 64 KiB. Larger buffers shrink as before.
  The change is confined to the Stream conversion used by the server.
  It adds no borrowing or unsafe operations. Keep read buffers unchanged.
  The bound concerns drained buffers. Outstanding bytes for a slow
  reader can require more space. The [new test](data/test-H.json)
  exercises both sides of the limit and complete consumption.
- C is the one integration of both patches. For clarity we use **N**
  and **P** for the socket change without and with PGO below.

[Resize counters](patches/counts.patch) on separate build M recorded
5,120 growths above preload on the [ordinary run](data/probe-ordinary.json)
and 78,080 on [large](data/probe-large.json), exactly one per large
reply including the ordinary warm-up. Each added 48 KiB. The large
phase asked for about 1.17 GiB/s of additional capacity cumulatively.
This counts realloc requests. It does not measure physical copies.
If all 32 live connections keep an extra 48 KiB, the capacity cost is
1.5 MiB. The observed idle gauge rose from 1,056 to 2,592 KiB including
the admin session. It fell to 32 KiB after closing the clients.

### Reproduce the latency mechanism

Send two misses in a single write to one socket. Measure from completing
that write through receipt of both replies. The server processes one
request and attempts a flush before the next. With a small unacknowledged
reply the next small send can wait. Also send the commands separately
with a 250 µs sleep and vary the receiver's Linux TCP_QUICKACK request.
The option may change during traffic. It is a diagnostic, not a permanent
setting.

| Median of 24 pairs, µs | A | B | N | H | C |
|---|---:|---:|---:|---:|---:|
| One write, default client ACKs | 43,920 | 43,841 | 19 | 43,920 | 19 |
| Separate writes, request deferred ACK | 21 | 21 | 21 | 21 | 21 |

[Diagnostic](ack.py) · [A](data/ack-A-0-None.json) · [N](data/ack-N-0-None.json)

TCP_NODELAY removes the long wait in this controlled case. Spacing the
two requests apart also changes it. These observations support a Nagle
and delayed-ACK interaction. We cannot assign every slow request in
the main experiment to this cause.

In [development](development.py), two 128k ordinary trials gave A p99
16.4 and 16.6 µs, N 17.4 and 16.9, H 17.8 and 17.1. On large replies
the single A/N/H comparison was 25.7/30.5/25.8 µs. Neither patch
improved these particular trials. The long wait did not occur in A.

On the six-second [integration trace](data/integration/) A, N, H and
C gave 22.2, 22.8, 264.8 and 24.0 µs p99. The combined edit did not
improve N. [Instrumenting H](data/reuse-large.json) showed just 32
growths after preload and none after warm-up on either workload.
Eliminating resizing worked. Retaining the extra allocation did
not earn its keep on this evidence. Select N alone.

A, N, H and C passed the upstream tests, including both integrations.
H and C passed one additional test. Two simultaneous test launches
initially contended for the test port. Rerun them serially. One B
fixture run also saw a reset on immediate reconnection after deliberately
cancelling a pipeline. The final fixture waits for the old session's
buffer gauge to drop before reconnecting. All scored executables passed
that version. Immediate reconnection remains unresolved. The timed
traces never cancel a request or reconnect mid-run.

## 13.3 — Compare at fixed offered load

**Aim.** Does the change solve a recurring problem on normal data
connections, and what does it cost when the server has no pending
small write? Compare the same sources and training requests with
compiler PGO off and on. Retain the CPU cost of losing batching.

| Label | Source | Profile | Executable text bytes (GNU size) |
|---|---|---|---:|
| [A](data/build-A.json) | Original | None | 6,991,166 |
| [B](data/build-B.json) | Original | [Ordinary](data/train-B.json) | 6,511,558 |
| [N](data/build-N.json) | TCP_NODELAY | None | 6,993,390 |
| [P](data/build-P.json) | TCP_NODELAY | [Own ordinary](data/train-P.json) | 6,512,058 |

Each training build ran a 64k/s schedule, one second of warm-up and
six seconds of ordinary traffic. The [worker block counts](data/profile.csv)
include 450,240 in each, matching 2,208 preload writes, 448,000 requests
and 32 final reads. B's instrumented run had 32 replies outstanding at
the nominal stop, all delivered in the drain. P's had none. Shut down
with SIGTERM, wait for a clean exit, merge the raw counters and check
for instrumentation sections and profile warnings on the target
builds. [Linked code](data/linked.csv) shows a separate 23,379-byte
worker read function on A and N. On B and P it disappears and the
worker entry wrapper grows from 3,448 to about 25,000 bytes. Session
flush shrinks from 1,179 bytes and 22 call sites to 901 and 16. This
is consistent with different inlining. It cannot explain individual
timing differences on its own.

[Freeze](data/freeze-steady.json) at 8ffc3d8 fixes two rates and
nine shuffled paired runs at each. Compared with the plan we shortened
the repeated observations to nine seconds each and retained separate
continuous 90-second checks on A and N. This gives 432,000 or 1,152,000
measured arrivals per trial and repeated independent initial states.
Time to enter a slow state may exceed a trial. The short runs cannot
establish sustained PGO behaviour. The synthetic schedule is deliberately
regular. At a given rate each socket gets a request every 32 arrivals.

### Fixed-rate results

Medians of nine run quantiles in µs. The slow column counts trials
with p99 above 100 µs, a descriptive cutoff added after seeing late
switches in early trials. Late counts **requests** over the predeclared
1 ms deadline, summed over nine trials. CPU is µs per request.

| Rate/s | Arm | p50 | p95 | p99 | p99.9 | Slow runs | Late requests | CPU |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 48k | A | 11.77 | 13.98 | 675.65 | 676.54 | 5 | 621 | 7.64 |
| 48k | B | 11.61 | 12.30 | 16.89 | 20.91 | 3 | 1,152 | 7.63 |
| 48k | N | 11.74 | 12.42 | 17.08 | 22.94 | 0 | 416 | 7.73 |
| 48k | P | 11.60 | 12.28 | 16.95 | 20.35 | 0 | 790 | 7.64 |
| 128k | A | 11.11 | 12.92 | 16.71 | 23.59 | 0 | 0 | 6.84 |
| 128k | B | 11.04 | 12.87 | 17.06 | 24.30 | 3 | 677 | 6.78 |
| 128k | N | 11.11 | 12.93 | 16.82 | 24.38 | 0 | 264 | 6.85 |
| 128k | P | 11.03 | 12.79 | 16.54 | 23.18 | 0 | 108 | 6.78 |

[Scores](data/steady-score.csv) · [Paired ratios](data/steady-pairs.csv) ·
[Individual runs](data/steady-runs.csv) · [Classes](data/steady-classes.csv) ·
[One-second windows](data/steady-windows.csv) · [Raw 48k](data/low/) ·
[Raw 128k](data/busy/)

**Primary result.** At 128k, N/A p99 was 1.006 [0.990, 1.022] and
P/A 0.993 [0.980, 1.034]. Brackets give the second and eighth paired
ratios. The source edit did not materially improve primary p99.
Large-hit A p99 was 23.75 µs against 15.50 for small hits. Every arm
completed essentially the offered rate, with all replies checked by
the end of the drain. Each arm served 10,368,000 measured requests at
128k and 3,888,000 at 48k. Median sampled peak RSS ranged from 707,328
to 707,988 KiB, including the cache. All four had 1,056 KiB of session
buffers at idle.

At 48k, N/A was 0.025 [0.025, 1.018]. The single ratio hides two
very different outcomes. N avoided a delay near the 667 µs socket
interval in five pairs. In the others the reference already had a
short tail. The smaller median p99 of B compared with A is especially
misleading. B/A's paired median was 0.972 [0.025, 40.591]. The two
builds rarely entered the slow state in the same round. At 128k B
entered it three times, at roughly the 250 µs socket interval, while
A never did in this set.

**CPU and risk.** PGO on N reduced median paired CPU by 1.2% and
1.0% at low and busy rates respectively. N/A cost 1.0% and 0.2% more.
When the baseline queued replies the CPU tradeoff could be much
larger. Neither build with TCP_NODELAY reproduced the 40 ms drain
in these runs, yet both missed some deadlines. For example, busy N
had 154 late requests on seed 1001 with a worst wait of 4.55 ms.
A flat p99 does not guarantee a deadline. We retained every trial.
Use the longer runs to check whether the apparent absence of slow
windows on busy A lasts.

## 13.4 — Same requests, different histories

**Aim.** Check whether the application profile needs to describe the
order of requests as well as their frequencies. Inspect recovery on
the same process and sockets. Use [independent seeds](data/freeze-history.json)
at 128k/s. Group trials by seed, shuffle trace order, then shuffle the
four builds within each trace. Each experiment starts with a fresh
preload. Keep all windows of each trial on the same 32 connections.

The control stays at 1% large hits. The burst raises the middle three
seconds to 20% then returns to 1%. The redistributed trace permutes
immutable hits across the whole nine seconds. Each burst and redistributed
pair contains 84,480 large hits. The [generator test](schedule_tests.rs)
checks per-connection request equality after sorting, unchanged slots
for misses, writes and mutable reads, version order, and identical
control and burst prefixes and suffixes. Identical keys and values
give the same total application payload per pair.

![Small-hit latency in each second of every short run](windows.svg)

The five columns show nine runs each. A row in the last three columns
uses the same seed across all three schedules. The first two columns
use a different set of seeds. The warm colours show that once the
original builds start delaying small replies, they often continue
through the end of the run. Interruptions also occur on steady traffic.

| Arm | Control p99 µs | Burst p99 µs | Redistributed p99 µs | Paired burst / redistributed p99 | CPU ratio |
|---|---:|---:|---:|---:|---:|
| A | 16.40 | 21.73 | 21.35 | 1.082 [0.081, 13.462] | 0.997 |
| B | 18.93 | 21.26 | 19.76 | 1.055 [0.083, 1.114] | 0.998 |
| N | 16.69 | 21.98 | 19.54 | 1.132 [1.084, 1.226] | 0.997 |
| P | 16.28 | 20.91 | 19.33 | 1.089 [1.061, 1.130] | 0.998 |

[Runs](data/history-runs.csv) · [Scores](data/history-score.csv) ·
[Per-class timings](data/history-classes.csv) · [Paired ordering](data/order.csv) ·
[Summary](data/order-summary.csv) · [Histograms](data/history/)

**Ordering mattered even at fixed volume.** On N and P burst p99
exceeded redistributed p99 in all nine pairs each. The small-hit
p99 in the middle phase rose from 17.50 to 23.25 µs on N and from
17.00 to 21.25 µs on P. The effect survives restricting attention
to one reply size. Median paired CPU per request changed by less
than 0.4%. Longer jobs arriving together make a difference to
other clients even when aggregate work is almost the same.
The paired bands on A and B are too wide for the same attribution.

**Recovery.** Require two consecutive seconds with small-hit p99
at most the matched time control plus max(5 µs, 20% of control).
[All nine N trials](data/recovery.csv) qualified in the first two
seconds back. Eight P trials qualified then, one in the third.
Two A and two B trials had not qualified after three seconds.
This is a relative test. A on seed 2009 passed with a slow control
and a slow final phase. The typical idle session gauge returned to
1,056 KiB on every arm. There was no comparable persistent increase
in median sampled RSS. The one-second samples can miss transient peaks.

**Retained anomaly.** N seed 2009 had p99 of 66.28 ms in the burst
trial and missed 105,541 deadlines. At the end of its fourth second
9,081 requests from that second were still outstanding. Its worker's
sibling was busy for 48 of 101 ticks and run-wide p99 send lag reached
39.39 ms. Send-to-reply p99 also reached 35.18 ms. The joint delay is
consistent with host contention and backlog. It cannot establish a
specific hardware cause. This trial remains in the tables and accounts
for almost all 107,369 late requests on N in that comparison.

### Sustained operation and a second worker

Each long run held the same 32 sockets open for 90 measured seconds
at 128k/s. Each row is one observation of 11.52 million requests.
The shifted pair used 30 seconds per phase. Keep these separate
from the nine-round medians.

| Traffic | Build | p50 µs | p99 µs | Seconds with p99 >100 µs | CPU µs/request | Missed 1 ms |
|---|---|---:|---:|---:|---:|---:|
| Ordinary | A | 259.46 | 268.11 | 58 | 5.68 | 58,869 |
| Ordinary | N | 11.11 | 16.73 | 0 | 6.86 | 693 |
| Burst | A | 261.31 | 265.03 | 82 | 4.89 | 1,001 |
| Burst | N | 11.38 | 23.16 | 0 | 7.04 | 146 |

[Times](data/long-score.csv) · [Per-second observations](data/long-windows.csv) ·
[By phase](data/long-phases.csv) · [Histograms](data/long/)

**Duration changed the conclusion.** Ordinary A stayed fast for 32
seconds, longer than every short trial. Burst A changed after eight
seconds, well before the large phase began. Both stayed slow until
disconnection. The burst cannot be necessary to trigger this behaviour.
N's small-hit p99 across the three burst phases was 15.75, 25.75 and
16.00 µs. All four idle gauges were 1,056 KiB. We saw no steady
growth of session capacity over these intervals.

In the burst pair the worker sibling was active for 0.12% and 0.41%
of ticks. The socket change spent **44% more CPU per request** in
that pair. More immediate sends can mean less batching. The rate
was fixed, so this CPU penalty need not imply a capacity loss of
the same size. With [two workers](data/multi/) and one nine-second
burst pair, both stayed fast (18.84 and 18.59 µs p99) and used about
7.34 µs of aggregate server CPU per request. Sampled peak RSS rose
from about 708,000 to 792,000 KiB. That short pair cannot establish
a scaling curve.

**Interference.** The first ordinary A had 9% sibling activity,
including 71% over seconds 76–80. Its late count needs particular
caution. The first two N attempts then hit the one-second client
timeout during concurrent work on the host. [Partial counts](data/long/aborted.txt)
including warm-up record 11,333,557 and 3,082,492 checked responses
respectively out of 11,648,000 scheduled each. We observed 2,013
and 1,438 more writes than complete replies at abort. Remaining
arrivals were unsent. Those attempts failed. They provide no complete
quantile. After the other workload exited we waited for sustained low
pressure and used the same frozen job again. The table shows the
completed run. Its sibling was active for 0.25% of ticks.

### Longer PGO follow-up

The first steady trials prompted an [additional freeze](data/freeze-duration.json)
before these runs. B and P use seed 4101 at 128k like the ordinary A
and N above, in a separate later block. At 48k all four builds use
seed 4104. These are single 90-second observations. Do not combine
them with the short-trial medians.

| Rate/s | Arm | p99 µs | Seconds with p99 >100 µs | µs CPU/request | Missed 1 ms |
|---:|---|---:|---:|---:|---:|
| 48k | A | 681.19 | 87 | 4.58 | 284 |
| 48k | B | 680.93 | 74 | 5.32 | 240 |
| 48k | N | 16.89 | 0 | 7.77 | 39 |
| 48k | P | 17.00 | 0 | 7.64 | 170 |
| 128k | B | 263.76 | 71 | 6.26 | 264 |
| 128k | P | 16.85 | 1 | 6.79 | 927 |

[Full scores](data/duration-score.csv) · [Windows](data/duration-windows.csv) ·
[Busy histograms](data/duration/) · [Low-rate histograms](data/light90/)

A at 48k switched after three seconds and B after sixteen. B at 128k
switched after nineteen. Each stayed slow. PGO changed the compiled
implementation without removing the socket behaviour. At low rate N
used 69% more CPU per request than A, P 44% more than B. The fraction
of time spent waiting differs across these runs. These costs belong
to the resulting service behaviour under this traffic. They are not
estimates of the cost of the socket option itself.

P at 128k also illustrates why to count misses directly. Its one slow
second and 927 late requests coexist with a short whole-run p99.
B's longer delay often remained under 1 ms. Which behaviour is
preferable depends on the latency objective and CPU budget.

### Repeat the interference-sensitive cases

**Aim.** Keep the measured executable and schedule constant. Check
two unusual cases after unrelated compute-intensive work finished.
Wait for twelve seconds of high idle time and low host pressure
before each launch. Both [replays](data/repeat-score.csv) checked all
responses. We report them separately from the frozen comparisons.

| Trial | Worker sibling busy | p99 | p99 send lag | Missed 1 ms |
|---|---:|---:|---:|---:|
| N burst 2009 | 5.56% | 66.28 ms | 39.39 ms | 105,541 |
| Same N repeated | 0.56% | 22.39 µs | 0.08 µs | 0 |
| A ordinary 4101 | 8.96% | 268.11 µs | 3.50 µs | 58,869 |
| Same A repeated | 0.52% | 264.20 µs | 3.35 µs | 142 |

**Conclusion.** The extreme burst stall did not recur. The sustained
socket effect did. Ordinary A switched after 42 seconds on the repeat
and stayed slow for the remaining 48. Its CPU cost was 5.75 µs per
request, compared with N's 6.86 µs on the completed run. Changing
the time spent in each state changes the whole-run median radically.
Keep the distribution, timing of the transition and host observations.
A short throughput test would miss the reason to change the socket.

### Retrain after the change

**Aim.** Test whether the compiler can recover the change in request
distribution and whether that would alter the source decision. Keep
the instrumentation executable for each unchanged source and use a new
profile directory. Repeat the 64k/s training schedule with a two-second
large-reply phase in the middle of six measured seconds and seed 112.
Counted worker requests again matched 450,240 on both builds. The
[freeze](data/freeze-refresh.json) precedes 36 runs on seeds 3001–3009.
They use a nine-second burst trace at 128k/s. Compare old and new
compiler choices together. No source repair was indicated.

| Source | Ordinary training p99 µs | Shifted training p99 µs | Paired new / old | Paired CPU ratio |
|---|---:|---:|---|---:|
| Original | B 21.64 | [Y](data/train-Y.json) 21.64 | 1.007 [0.944, 12.506] | 0.999 |
| TCP_NODELAY | P 21.10 | [Z](data/train-Z.json) 21.00 | 1.004 [0.986, 1.100] | 1.000 |

[Paired results](data/refresh-pairs.csv) · [Scores](data/refresh-score.csv) ·
[All trials](data/refresh-runs.csv) · [Class results](data/refresh-classes.csv)

**Conclusion.** No repeatable saving from retraining. B exceeded 100 µs
p99 once and Y three times. Neither P nor Z did so. In the controlled
two-request probe [Y](data/ack-Y-0-None.json) still waited about 44 ms
and [Z](data/ack-Z-0-None.json) about 18 µs. Preserve the socket
decision for clients sensitive to this effect. Refreshing the profile
would not address it. We did not establish equivalence of the two
profiles or a benefit from carrying stale profiles across code changes.

### How much headroom remains?

**Aim.** Check whether the extra CPU cost matters at higher offered
rates. After the comparisons above, [probe](capacity.py) each build
once per step in shuffled order with seed 501, one second of ordinary
warm-up and three scored seconds. This is a check for overload.
It cannot establish a sustainable peak or a safe production limit.

| Mix | Offered/s | A p99 | N p99 | A within 1 ms/s | N within 1 ms/s |
|---|---:|---:|---:|---:|---:|
| Ordinary | 160k | 20 µs | 18 µs | 160,000 | 160,000 |
| Ordinary | 192k | 182 µs | 521 ms | 191,989 | 167 |
| Ordinary | 224k | 158 µs | timeout | 223,989 | — |
| Ordinary | 256k | 139 µs | timeout | 255,989 | — |
| Large | 128k | 26 µs | 25 µs | 128,000 | 128,000 |
| Large | 160k | 218 µs | 337 ms | 159,989 | 2,200 |
| Large | 192k | 21 ms | timeout | 181,319 | — |

[All builds](data/capacity-score.csv) include the completion rate to
the nominal stop and the deadline rate including the drain. Six N/P
probes reached the one-second timeout. The individual JSON files
preserve the reported thread counts. No percentile is assigned to
an incomplete run.

At 192k ordinary, N completed about 170k/s by the nominal stop but
missed 575,498 of 576,000 deadlines. Its p99 send lag alone reached
512 ms and one client thread had 910 pending requests. Server CPU
in the nominal window rose from 3.84 to 5.21 µs per scheduled request.
This excludes work during the drain. P also fell behind,
as did both socket variants at 160k large. This measures the entire
replay system under backpressure. We cannot attribute those delays
solely to time inside the server. A and B also differed sharply at
192k large. One observation each cannot establish a PGO advantage.

**Conclusion.** The socket change can give up substantial throughput
headroom. At 160k ordinary all four probes met every deadline, but
only A and B continued to do so for nearly all requests at 192k.
Retain the original policy as an option for high offered rates.

## What to carry forward

In [Experiment 12](../12-profile-guided-improvement/application-report.md)
each ripgrep search began in a fresh process. Here the same connection
could stay fast for tens of seconds before replies started waiting for
the next request. A CPU profile alone gave little reason to investigate
those waits. Timing from intended arrival, keeping the drain and
examining consecutive windows made the delay visible. The two-command
probe then isolated a useful socket decision.

- **Keep the original buffer policy.** Reconsider bounded retention if
  growth or copying becomes a measured CPU bottleneck. Price the idle
  memory at the expected number of live connections.
- **Choose a socket policy for the traffic.** For latency-sensitive
  clients at the measured moderate loads, try TCP_NODELAY with an
  explicit CPU budget. Recheck on changes to arrival spacing, client
  batching, connection count, network latency or offered load. This
  synthetic loopback study does not establish a production default.
- **Keep time order in the workload record.** The same requests
  affected small replies differently when clustered. This changed
  latency without establishing a reversal of the preferred build.
  Preserve the schedule, per-class histograms, send lag, deadline
  counts and recovery windows alongside compiler profiles. The small
  PGO CPU differences were not repeated across code placements.
  We cannot attribute them to particular compiler decisions.

The [audit](audit13.py) covers 228 completed trials in five frozen
groups, with 311,616,000 scored requests. Repeats, calibration, probes
and interrupted attempts are separate. We checked replies during
timing and read back the final mutable keys. Separate fixtures and
[schedule tests](schedule_tests.rs) covered protocol and ordering
cases. We omitted the planned second full untimed replay. These
checks leave immediate reconnect after cancellation unresolved.

**Next test.** Hold requests and bytes fixed and vary regular, jittered
and batched arrivals on the same connections. Compare packet counts,
CPU and deadlines over repeated long runs, including near overload.
That would distinguish a benefit specific to the regular per-socket
cadence from one that also applies to bursty clients.
