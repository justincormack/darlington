# What the comparisons measure

[Plan](../../experiment-26-diversity-density.md) · [registration and cutoffs](protocol.md) · [pilot](pilot.md) · [reproduction](reproduce.md)

## Tasks

Both are safe Rust request kernels with a fixed caller and an independent ordered-map oracle. They model a reusable immutable index and a billing hot path. Neither is a whole application. The candidate is a separate compilation unit. Search changes its source, leaving the caller at O3. The pinned standard library is shared. Compiler level varies only on the candidate side of the boundary.

- **Lookup** uses arbitrary 18-bit keys. Last writer wins, including duplicates. Encode an arbitrary 32-bit value as its widened successor, leaving zero for missing keys. Return all answers in query order. A request includes building the index once, answering B batches and destruction. About two thirds of the queries come from existing rows.
- **Billing** accepts each 16-byte event whose score meets the floor and whose tags intersect a caller mask. Emit all 1,024 groups in order with exact counts and wrapping 64-bit totals. Charge any layout conversion, intermediate storage, sampling and dispatch. Empty inputs, zero masks and overflow are legal.

| Class | Rows, batches × keys, key universe | Events and qualifying regime |
| --- | --- | --- |
| 0 | 512, 1 × 64, 262144 | 1027, low tag bit |
| 1 | 8192, 1 × 4096, 65536 | 32771, approximately half pass the score filter |
| 2 | 8192, 12 × 4096, 65536 | 65539, 90% concentrate in one group, most qualify |
| 3 | 32768, 4 × 8192, 262144 | 131071, 128-row group runs and 512-row score runs |
| 4, shifted | 97, 1 × 13, 262144 | 524291, near-empty selection |
| 5, shifted | 65537, 16 × 2049, 2048 with hot queries | 4099, two groups, almost all qualify |

Only 0–3 contribute to selection and the primary metric. The two shifted
generators replace the corresponding pilot distributions. The search agents
saw the public generator and could read the complete public distribution.
All scored outputs were checked after each timing using a separate identical
request. The result and index are destroyed inside the clock. Probe-only
runs check heap growth under a counting allocator, including separately
constructed adversarial requests. Neither tests nor the Rust type system
prove semantic equivalence, upper bounds on arbitrary resource use or
constant-time access.

## Two separate experiments

The **matched** comparison holds the initial program constant. Conventional
seeds in lookup/ and pipeline/ use K=1 and ALT=false. A fresh agent per task
provided the second set. All ten families enter automation under both seed
choices. The primary ten enter independent agent refinement, plus repeat
sessions on sorted and fused. All routes keep the seed available. The
ten-point generator changes K, ALT or an inline attribute. Depending on
source, this changes loop widths, branch expressions, reservation or layout
parameters. It does not synthesise new data structures. A parameter can
disappear entirely in native code.

The O0–O3 screens time the **same starting program** once or five times
after warm-up. These use a different seed from search. Each route picks the
fastest public four-class geometric mean it found per family before cutoff.
For a given shortlist the opportunity loss is the lowest reserve time among
survivors divided by the lowest among all five at the same horizon. A loss
above 1.05 is harmful. The actual policy instead picks the lowest *public*
score among survivors. These can disagree. The class diagnostics re-rank
those same nominations. A stale screen ranks by the original mixture when
evaluating the shifted class. Held-out pairs are bucket/merge and
selected/columns. No fit uses either pair.

The **delivery** comparison starts from sorted or fused with a common
measured fallback. C compiles that starter, D tunes it, A gets open search,
X gets open search plus the tuner and a request to log decisions. In each
block a separate discovery agent proposes a portfolio. A fixed rule retains
the starter and the first success for each new strategy, up to five. A
fresh local and a fresh open agent receive identical files and public
scores. Automation can tune all or use only two families. H chooses two
via an O1 quick screen, with the whole discovered portfolio still eligible.
The O0, O2, O3, random and stratified alternatives replay the same stream.
No later reserve result can dislodge an unsuccessful nominee.

The live tool clock includes thinking, tool calls, compilation, testing
and waiting. A cutoff can interrupt a session. Completed eligible trials
remain available. Replays debit measured operations serially, including
one starter and the whole 90-second discovery allowance at the fork.
Enumeration and Python process overhead outside the logged operations
remain unpriced. Native confirmation, profiling and the independent audit
are study costs. There is no online price estimate for those services.
Comparisons use equal ceilings. A policy can finish early.

## Interpretation

A reserve time is the median of three seed-specific geometric means of
class medians. Ratios to a fixed reference are medians of paired
seed-specific ratios. The reference is the fastest conventional untuned O3
program on two separate confirmation seeds. Rankings use absolute times.
This reference is a threshold benchmark, never an extra starting program
given to the agents. Three independent blocks per task support descriptive
comparisons. The two timings of one executable, multiple input regimes,
replayed policies, attempts and overlapping nominations do not add
independent trials. The main measurements use separate pinned processes
with the same input seeds. The interleaved checks also use a common core
within each task/placement and a shuffled order for each seed.

A peak measures extra live requested bytes during the call. It excludes the
common input, oracle, allocator bookkeeping and stack storage. Timing an
index phase separately can be misleading if a candidate deliberately
defers work until a query. The whole request remains primary.

## Family boundary checks

The primary unit is the algorithm with its traversals and materialisation.
Tile width is local even for two-row column tiles. Bit masks that identify
the qualifying records within one short block before conditionally
scattering or materialising the survivors are local. They do not add a
traversal of the whole input. A caller predicate specialisation such as
floor zero within one conditional loop is also local. In contrast, adding
a separate rejection scan over blocks, or switching to another index,
changes the strategy. Swapping u32 and u16 offsets with the same chains
and a sufficient length bound is local. Indirect payload access through a
row offset changes the dependency and is structural.

Before scoring, repeat the affected matched decisions under a stricter
boundary that also excludes bit enumeration within a small block, moving
the column arrays onto the stack, or separately specialising a zero
threshold. Apply the stricter width distinction to narrowed chain links
in local lookup block 3. Keep the same clocks including the omitted work.
A fine split on compact payloads would already have given lookup blocks
1 and 3 a fifth portfolio entry. A coarse split that merges all the
small/large hybrids gives three, three and four entries. These counts
describe sensitivity of diversity only. The agent continuations cannot
be replayed with different information.

## Fork ancestry from submitted sources and decision notes

All six local sessions worked on the public favourite. Lookup 1 and 2
kept p2, lookup 3 kept p3. Their changes included unrolling, narrowing
links, bounds expressions and outlining growth. The three billing sessions
tuned p4 using block width, predicate forms and sampling thresholds. No
primary exclusion was necessary. A time limit could interrupt further work.

| Block | Open continuation |
| --- | --- |
| Lookup 1 | Combined chain and compact layout details from p3 and p2, then tuned range checks and capacities |
| Lookup 2 | Tried a cached row with reverse fallback, then returned to chains with compact or offset payloads |
| Lookup 3 | Tested compact and indirect entries from p3 and tuned range handling and link width |
| Billing 1 | Added sparse exception masks and a block rejection scan to p4 |
| Billing 2 | Added score-OR block rejection and specialised predicates to p4 |
| Billing 3 | Changed the hot register path and combined a speculative uniform reduction with a check |

The open sessions include local work. A supplied strategy can remain the
winner even if a genuinely new strategy was attempted. Classify the policy
by permission and interpret it using the actual ancestry.
