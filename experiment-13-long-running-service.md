# Experiment 13 — Profile-directed improvement in a long-running Rust service

**Completed.** See the [report](experiments/13-long-running-service/report.md),
[decision log](experiments/13-long-running-service/NOTES.md) and
[reproduction instructions](experiments/13-long-running-service/reproduce.md).
The plan below preserves the original design. The repeated trials ran
for nine seconds each, with separate continuous 90-second checks.
Those longer checks exposed a sustained delay missed by the short
baseline at the busy rate. The report separates interrupted attempts,
quiet-host repeats and the final overload probes.

## Aim

Can we reduce recurring work in a running service **without making slow
requests slower or retaining too much memory after traffic changes**?

[Experiment 12](experiments/12-profile-guided-improvement/application-report.md)
measured a fresh ripgrep process for every search. The program could
release everything at exit. Here the same workers, connections and cache
live through several phases. A change can save allocations now and leave
a cost for later requests. [Experiment 07](experiments/07-rust-selection/report.md)
already found that reuse could hurt callers retaining snapshots.

The primary comparison is client p99 latency at the same busy offered
rate. Report it alongside useful throughput, server CPU per request and
retained memory. Also ask whether two workloads with the same requests
in a different order favour different implementations. That would give
us a reason to keep more than aggregate profile counts.

## 13.1 — Establish the service and the measurement

Use [Pelikan Segcache](https://github.com/pelikan-io/pelikan/tree/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/server/segcache)
at `cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8`. It combines an existing
Rust network server, the Memcache text protocol and segment-based
in-memory storage. The [workers](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/docs/ARCHITECTURE.md#how-a-service-runs)
execute requests against shared storage. This tests a stateful service
on one machine. Durable writes, replication and a physical network
are outside the study.

Build `pelikan-segcache` with Rust 1.99.1, locked dependencies and the
upstream release settings. Record the source, lockfile, flags, allocator,
configuration and executable hashes. Start with one worker, 32 persistent
TCP connections and a 512 MiB heap. Use loopback and private ports for
data and administration. Disable HTTP, TLS and request logging where
configurable. Check the effective listeners and settings, including in
the [integration tests](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/server/segcache/tests/common.rs).
The [sample configuration](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/config/segcache.toml)
uses wildcard addresses. Override those defaults for this study.

### A replayable workload

Use a separate client on disjoint physical cores. Prefer an existing
driver if it can replay the schedule and check replies. Otherwise write
a small client for these operations. Generate schedules before timing.
Start with these proportions per 100 requests.

| Operation | Ordinary | Large-reply phase |
|---|---:|---:|
| GET hit, 256 B | 84 | 65 |
| GET hit, 32 KiB | 1 | 20 |
| GET miss | 10 | 10 |
| SET overwrite, 256 B | 5 | 5 |

Preload distinct sets of small and large values. Give each connection
its own mutable keys and allow shared immutable reads. Reserve a disjoint
namespace for misses. Include reads of previously overwritten keys.
Use versioned, non-numeric payloads, fixed flags and no expiration.
Hold key popularity, write sequence and connections fixed when changing
the large-read share. Size the heap and hash table from calibration,
including all writes over the longest run. Confirm zero unintended
evictions, expirations and misses. Memory pressure from eviction would
need a different experiment.

An independent map predicts each ordered reply and final mutable state.
Check status, flags, lengths, bytes, terminators and order in a full
untimed replay. Validate responses during timing too, using precomputed
expectations. Read back final state after draining. Exercise fragmented
input, pipelining, binary values, misses, multi-key replies, slow readers,
partial writes, disconnects and reconnection separately. Run relevant
upstream tests on each source, including both worker configurations.
Keep these fixtures out of training.

### Calibrate before changing code

- Schedule arrivals from a monotonic clock independently of earlier
  completions. Use a seeded arrival sequence. Record intended arrival,
  actual send and complete reply. Primary latency starts at intended
  arrival, so a stall cannot suppress the requests that would have
  waited. Also report send lag and send-to-reply latency.
- Bound pending work and set a timeout before evaluation. Account for
  every scheduled request, including unsent, late, failed and timed-out
  ones. Attribute requests to their arrival phase. Report completions
  per second during the window and drain time separately. If failures
  censor p99, report the bound and failure rate. Never reward dropped work.
- Sweep offered load on the original release using training traces.
  Find the highest sustainable rate in each phase with stable backlog,
  matching completions and no errors. Start at 30% and 80% of the lower
  rate. Check client headroom by increasing client resources and measuring
  scheduling lag. If the client limits the sweep, fix it or report the
  supported range. Freeze common absolute rates and a practical latency
  deadline before selecting changes.
- Reserve independent seeds and key sets for training, development and
  evaluation. Publish their generation rules, phase durations and hashes.
  Check that repeated baseline runs resolve useful differences before
  spending the improvement budget.

**Deliverable.** A validated baseline, throughput versus latency curves,
memory over time and a decision about whether the client and service are
ready for comparative measurements.

## 13.2 — Profile and choose at most two improvements

Write down the unaided choice first. Two source observations suggest
different costs to investigate.

1. A [GET](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/entrystore/src/segcache/memcache.rs)
   builds a list of [owned results](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/protocol/memcache/src/response/values.rs).
   Are allocations per hit or bytes copied material? Check whether a
   common single-key response can avoid an intermediate allocation.
2. [Sessions](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/session/src/lib.rs)
   start with 16 KiB buffers. The [buffer implementation](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/session/src/buffer.rs)
   can shrink on clear. Does actual traffic cause repeated growth and
   shrinkage? Would limited reuse save enough to justify the retained
   bytes per live connection?

Sample the server by thread and phase on original and compiler-PGO
builds. Relate CPU samples to elapsed time, queue growth, system calls
and client observations. Count allocations, reallocations and bytes by
site in separate diagnostic runs where they can change the decision.
Check the session buffer gauge against observed capacities. Distinguish
live values, queued output, spare buffer capacity, allocator retention
and process RSS. A preallocated cache can hide changes in transient memory.

Estimate the plausible saving from work per request and measured cost.
For reuse, bound extra capacity by connections × extra bytes per connection,
including both directions where relevant. Set a memory budget before
trying policies. If the evidence points to queueing, batching or storage
instead, change priority and explain why. Leave weak candidates alone.

Allow two opportunities, two implementations each and one integration.
Preserve snapshot bytes until a reply is owned by the output path.
Never hold a storage guard across socket backpressure. Check partial sends,
ordering, resource release and bounded retention under a slow reader.
Prefer safe changes and existing ownership boundaries. Record attempts,
tests, effort, negative findings and the simplest acceptable decision.

## 13.3 — Compare source decisions and compiler PGO

Repeat [12's four builds](experiment-12-profile-guided-improvement.md#comparisons-shared-by-both-studies).
A and B use original source, C and D the selected edits. B and D each
get their own Rust PGO profile on an identical ordinary training schedule.
Keep setup short relative to sustained traffic and quantify its share.
Drain requests, request [graceful shutdown](https://github.com/pelikan-io/pelikan/blob/cb2b7c0c4c5dc76f349736f1dfb20a8e5119dee8/src/core/server/src/process.rs)
and verify that the profiles include the worker paths. Confirm that
instrumentation can keep up with the training schedule. Use uninstrumented
binaries for timing. Retain useful ablations and avoid duplicate builds.

Freeze choices before opening the reserve. Start each paired trial from
a fresh process and identical preload. Score 90 seconds of ordinary
traffic at each of the two rates. Exclude launch and initial warm-up
from steady-state scores. Keep the process alive through the entire trace.
Use nine independent paired rounds with shuffled build order and the same
schedule within each round. Pin server and client separately, monitor
siblings and host pressure, and retain noisy trials with explanations.

Report whole-request and per-class p50, p95, p99, deadline misses, correct
completions/s, CPU per completion, peak and retained memory. Keep per-window
histograms with sample counts, queue depths and memory samples. Report
p99.9 only with enough observations. Compute each quantile from its
request distribution, then report paired run ratios and their second,
median and eighth order statistics. Do not average percentiles or count
time windows as independent trials. Compare sustainable capacity separately
from fixed-rate latency. Inspect linked code and repeat surprising small
effects across placements before attributing them. Defer BOLT unless
placement becomes consequential again.

## 13.4 — Does the history of requests matter?

Use the busy rate. Keep the same warmed connections within each run.
Start with three 30-second phases. Freeze durations after checking sample counts and
memory stability on training. Run all four frozen builds.

| Trace | First | Middle | Last | Question |
|---|---|---|---|---|
| Control | Ordinary | Ordinary | Ordinary | What drifts with time alone? |
| Shift | Ordinary | Large replies | Ordinary | What persists after the burst? |
| Redistributed | Even mix | Even mix | Even mix | Does ordering matter at equal totals? |

Make the first and last windows identical between control and shift.
For the even mix, spread the shift trace’s large reads evenly across all
three phases. Permute only immutable reads across their scheduled
slots, preserving per-connection totals, write dependencies, arrival
times and total response bytes. Keep the same number of large requests as in the shift trace.
Compare small-hit latency separately so the larger replies cannot change
the conclusion merely by moving the mixture percentile.

Track backlog, deadline misses, buffer capacity and RSS through the return
to ordinary traffic and an idle interval with connections still open.
Compare with the control at the same elapsed time. Predefine recovery
using baseline variation and consecutive windows. Report failure to recover
within the observation period. Check memory again after closing connections.
Repeat the most informative pair for longer to catch deferred reclamation
or accumulation. If feasible, repeat that pair with multiple workers.

Separately train fresh B and D on independent shifted traffic. Test them
beside the carried builds on a fresh shifted reserve. Allow one source
repair or switch if training evidence warrants it, with a matching
profile and the same checks. Separate gains from retraining, changing
the source and simply starting a fresh process.

## Record and conclusions

Commit each piece under `experiments/13-long-running-service/` with aims,
predictions, results, conclusions and changes to later pieces. Keep
patches, fixtures, workload manifests, build and profile identities,
raw histograms, summaries and reproduction commands. Extend the
[existing record checks](experiments/12-profile-guided-improvement/audit12.py)
only where useful.

Conclude what profiling changed, whether reduced allocation translated
into lower client latency, what memory or recovery cost it imposed and
whether ordering supplied information missing from aggregate counts.
State which workload change should trigger a review. A result favouring
the original implementation or a bounded policy over maximum reuse is
useful. Keep recommendations scoped to the measured load and machine.
