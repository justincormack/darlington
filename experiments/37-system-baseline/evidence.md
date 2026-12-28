# What the agents knew

## Independent sessions

[Manifest](workers/manifest.csv) · [worker trial endpoints](workers/development.csv) · [assessor](workers/C.md) · [instrumentation](data/profile.txt)

The matched release orders were A1 then B1, B2 then A2. Each was a fresh session of the same model with a private Git history, an ordinary compiler and no other branches or later results in its task packet. Isolation was procedural in a shared account. Heavy work and timing used an exclusive lock. Controller builds occasionally queued on it too. All four completed three rounds before ten minutes. This is a comparison at equal **round caps** with a common 30-minute ceiling, not four 30-minute trajectories. In a time comparison charge the observed elapsed seconds, including waits.

| Worker | Initial priorities in order | First recorded estimate for search, weighted saving | Development saving at CP1 / CP2 / CP3 |
|---|---|---|---|
|[A1](workers/A1.md) | Search, range stepping, page handling | 5–11% | 3.5 / 11.6 / 12.9% |
|[B1](workers/B1.md) | Search, page acquisition, range guards | 7–11% | 0.0 / 8.7 / 20.7% |
|[B2](workers/B2.md) | Search, page reuse, range guards | 5–10% | 4.9 / 10.8 / 15.8% |
|[A2](workers/A2.md) | Search, page traffic, range iteration | 5–11% | 3.4 / 7.1 / 17.4% |

First development population per round, additional final runs retained. C had the baseline pilot with elapsed costs and system activity plus the same user-cycle samples as B. C estimated 3.6–6.9% for search and raised two distinct possibilities, retaining branch pages per snapshot and copying short keys into range guards. C's first choice also matched both unseeded workers. Agreement is evidence that the first opportunity was easy to discover here. C provided no ground truth about the alternatives.

| Worker | Rank and obligations | First passing development pair | First development evidence above 5% | Elapsed | Estimated investigation / implementation / validation |
|---|---:|---:|---:|---:|---:|
| A1 |50|96|145|283|101 / 68 / 114|
| B1 |38|79|148|283|120 / 80 / 80|
| B2 |24|68|175|364|135 / 85 / 145|
| A2 |36|80|158|326|110 / 72 / 144|

Seconds from logged start to the first record of each milestone. Obligations are first statements alongside the ranking, not time to a complete correctness argument. First evidence is when results were reported or reviewed, before full hidden assessment. Categories are worker estimates and may differ slightly from elapsed. Validation includes logs and waits. In aggregate, 466 seconds investigating exceeded 305 implementing. No worker labelled a whole round abandoned, though early variants would have made weak deliveries. CP1's cost also bought information and code used at CP2. No separate timing for declined ideas, client lock contention or token billing was available.

## How evidence changed the work

The point workload exposes two branch levels and one leaf per read. The low-hanging change was predictable fixed-width search, still using the key's own order. All workers kept the variable path. Their first weighted estimates exceeded their first development results. A1 and A2 followed the calls across the library/client boundary in disassembly. A1 exposed comparisons and entry offsets to the compiler, then separated range setup and leaf crossing. A2 also transferred leaf ownership and made a one-sided cursor path explicit. The latter carries a correctness obligation about inactive bounds.

B1's second round combined unpredictable selection, integer conversion visibility, page resolution and ownership transfer. Range still cost more than expected. The third targeted inlining around guard construction, drop and iteration. B2 acted on the guard cost earlier and changed its representation. Moving rare deferred removal state into a box reduces ordinary guard size but buys an allocation on that path. B2 then collected a fresh point profile, separated the cache miss path and improved lookup and page transfer. See the individual forecasts and decisions in the logs. These are bundles with sequential dependencies. No isolated causal credit is assigned to a single inline directive.

No one built a second retained page cache, a sensible risk to flag given snapshot lifetimes, pinning and cache budgets. Its value remains unknown. Neither group seriously addressed the 16 durable commits or file I/O in churn. That class had the longest elapsed duration but only 30% objective weight, and much of the time was scheduled inactivity and storage waiting. User-cycle samples omit kernel work. This is a reason to look at kernel and storage costs before concluding that local Rust improvements exhausted the opportunity.

## Scope of reuse

The high-value context spanned table and iterator APIs, key encodings and ordering, B-tree search and cursor state, page ownership, transaction visibility and cached file reads. Baseline point samples assign about 55% of user cycles to get and child selection alone. Range divides activity between client, iterator, drop and cursor. These are exclusive samples with inlining, not a fraction of source code. No file-access tracer was installed. Read footprints are lower bounds from named components in the logs. The larger proof questions were avoidable here by reusing the public API, comparator and page layout plus executable checks. Nothing in this case demonstrates a need for a new language or global optimisation archive.
