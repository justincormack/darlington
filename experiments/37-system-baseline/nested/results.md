# Fixed-width search at three scopes

[A1's first checkpoint](../workers/A1cp1.patch) was the first replayable change in the registered order. Its two fixed-width accessors share a search with count-driven iteration and data-dependent selection, still comparing in the key type's order. Variable widths take the previous path. The [independent forecast](forecast.md) saw [only this brief](brief.md) and [paired component measurements](isolated.csv).

| Scope | Population | Original ms | A1 CP1 ms | Paired saving | Saving per point request |
|---|---:|---:|---:|---:|---:|
| Isolated replay, elapsed | 51 |17.51|5.32|69.5%|63.2 ns|
| Isolated replay, elapsed | 81 |17.01|5.21|69.5%|61.7 ns|
| Through table and tree, CPU |32591|32.65|28.13|14.0%|23.3 ns|
| Through table and tree, CPU |47521|32.62|28.03|13.7%|23.4 ns|
| Point lifecycle, CPU |32591|34.72|30.28|11.1%|19.8 ns|
| Point lifecycle, CPU |47521|34.58|30.09|14.3%|25.7 ns|

Independent medians of times, paired ratios and paired differences. See [replay method](../README.md) and run `python3 nested/report.py` from the experiment directory. Each replay has 576,000 searches from 192,000 requests. The caller estimate of 45 ns (25–62) saved per request exceeded both observations. A simple multiplicative transfer from component to caller is particularly fragile here.

The diagnostic loop sees the queries and page identities directly. Actual traversal discovers the next page from the result of the preceding search and resolves it through the cache. Replay also puts concrete u64 operations in the library crate, while the ordinary executable instantiates generic operations across the library/client boundary. A1's disassembly found an out-of-line comparator in the client and later made primitive operations available for inlining. These are plausible sources of the gap. Data histories, build, wall versus CPU clock, dependent reads and replay overhead also differ. The gap cannot all be attributed to any one of them.

## What changed in the actual binaries

Median millions of user-mode events over five shuffled diagnostic runs, development 41/51. [Raw counts](../data/counters.csv) and [addresses and symbol sizes](../data/symbols.txt) refer to the ordinary release images. These diagnostics include open and close.

| Build | Point cycles | Point instructions | Point branch misses | Range cycles | Range instructions |
|---|---:|---:|---:|---:|---:|
| Reference |148.7|330.5|1.180|67.0|159.7|
| A1 CP1 |126.6|272.5|0.155|72.8|160.0|
| A1 CP2 |111.9|205.2|0.155|60.8|123.7|
| A1 CP3 |108.6|179.2|0.156|62.3|120.0|
| B1 CP3 |105.4|172.9|0.155|37.4|108.5|

The sharp reduction in point branch misses was already present at A1 CP1. Later instruction reductions were substantial even though branch misses hardly changed. In range, A1 CP1 reduced branch misses from about 89k to 63k while consuming **more** cycles. B1 CP3 has no separate emitted u64 table Range::next symbol and takes far fewer cycles. The patches bundle choices and also change placement. Symbol absence alone cannot establish how much an individual inline decision helped.
