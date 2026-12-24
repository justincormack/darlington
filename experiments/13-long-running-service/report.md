# Experiment 13 — What survives the next request?

[Plan](../../experiment-13-long-running-service.md) · [Decision log](NOTES.md) · [Host](data/environment.txt)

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
