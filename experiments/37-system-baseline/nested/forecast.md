# A1 cp1 independent forecast

Started 2026-12-28 16:29:56 UTC.

Across 18 measured pairs, mean replay time fell from 17.33 to 5.29 ms, saving 69.5% or 62.7 ns per three-search lookup. Both histories share a seed. I treat these as repeat timings with limited evidence on workload variation.

I expect the ordinary point caller to save **45 ns per lookup** (25–62 ns), about **29%** (16–40%) assuming 155 ns of the 177 ns lifecycle cost falls inside the caller. I assume about 72% of replay savings survive dependent page accesses, different inlining, and overlap with other work. This implies roughly 37% of baseline point CPU is sensitive to search, plausible given child_for_key and part of get.

| Class | Lifecycle CPU saving | Plausible range |
|---|---:|---:|
| Point | 25.4% | 14–35% |
| Range | 1.1% | −1–3% |
| Churn | 1.6% | −1–4% |
| Control | 0.0% | −3–3% |

I assume one lookup per scan start, unchanged row iteration, and roughly 32 ns saved per churn operation given partial search reuse. Durable commit costs stay fixed. Control has too few writes for a reliable signal.

**Weighted system CPU saving is 10.9%** (4.9–16.1%), applying 40/25/30/5 weights to class percentages. Bounds combine simultaneous extremes and represent scenarios, without statistical coverage guarantees.
Finished 2026-12-28 16:30:15 UTC.
