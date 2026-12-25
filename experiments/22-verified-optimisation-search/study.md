# Scored sessions and independent replay

Read the [frozen protocol](protocol.md) and [manifest](data/study.json)
first. Run commands in this directory with the dependencies in
[reproduce.md](reproduce.md). Use Python 3.13 and the repository's pinned
Lean toolchain. Work records, agent source and logs are untrusted.
Review them before rebuilding. Never execute archived command logs.

## Inspect the evidence

```sh
python3 inspect_study.py
python3 inspect_study.py 1Ccompact
python3 inspect_study.py 1Ccompact family.txt
python3 inspect_study.py 1Ccompact notes.txt
python3 inspect_study.py 1Ccompact 30
python3 inspect_study.py 2Bfifo events
python3 inspect_study.py 1Smatch prompt
```

The first digit identifies the block, the letter identifies the
workflow and the suffix names the task. Submission numbers start
at one and include failed attempts. Each [archive](data/trials/)
is a gzip-compressed JSON object containing its packet, initial file
identities, attempts, command events, snapshots, timing and available
usage. Thread identifiers are hashed and working paths shortened.
The local events and stderr streams stay under W. Generated source
outside Solution.lean is captured when submitted. A process killed
during a submission may leave only command evidence of that attempt.

## Repeat the live sessions

This step spends inference and replaces the work records. It is
unnecessary for offline analysis. Use a fresh disposable checkout
and work directory, the pinned toolchain and the recorded CLI on
a host with the same topology.

```sh
export W=$(mktemp -d)
mv data/trials "$W/published"
python3 dry.py
python3 launch.py run
```

The launcher validates the manifest before execution. Use
`python3 launch.py freeze` only for a new design or changed toolchain.
The [packet builder](tickets.py) gives each search a separate directory,
the same public files per task and only its assigned instructions.
The CLI receives a new ephemeral thread for every trial. Isolation is
procedural, including instructions to avoid other directories. The
shared service, host and tool caches can affect timings. The
[submission command](study/submit.py) serialises builds in a session,
archives failures and checks the exact Solution module in a fresh
directory. For the proof study it checks all proofs through a given
milestone. Checkpoints use completed records, with the first eligible
submission breaking equal training scores.

## What the costs measure

[Effort](data/effort.csv) records whole-turn counters and measured
submission phases. [Commands](data/commands.csv) separates the interval
since the previous submission, Lean elaboration, external proof check,
harness and native build, edge tests and training. The intervals
outside submissions can include concurrent work, testing, authoring,
idle or service time. A negative gap can occur if the preceding job
overlaps another action. Proof check time is only one component of
verification effort. Source elaboration includes proofs, and a single
agent turn does not expose inference counters split at each checkpoint.
FamilyStart measures the start of the first accepted family submission,
including other prior work. FamilyNext measures the median duration of
later successful family submissions. Neither isolates proof authorship.

[Matched](data/matched.csv) is cumulative from launch. A failed
milestone costs the full budget, with later failures adding no further
charge within that trial. Compare I and S within block.

## Search order controls

[Order simulations](data/orders.csv) use only successfully evaluated
members of each C session. To make reorderings feasible, charge all
time up to the last successful submission except the successful
submission intervals before starting each simulation. This includes
later design work, delays and failed attempts. Then charge the actual
elapsed cost of each submission in its new order. Replay the agent's
order under the same accounting and compare it with natural alphanumeric
order by submitted name and 256 seeded random permutations without
replacement. This systematic control requires no performance labels.
It is independent of the author's preferred order in family.txt.
Selection takes the best training timing present by the checkpoint.
Report its ratio at the first reserve placement, the only placement
available consistently across the pool. Keep missing scores explicit.
This is conditional on a realised pool. It cannot establish what a
different live search would have invented or chosen never to try.

## Reproduce scoring

To check the published assignments, proof records, identities and
derived tables from the raw data without executing submitted Lean
code or spending inference, run

```sh
python3 audit_study.py
python3 curves.py
```

The chart requires Matplotlib. The offline audit recomputes the
oracle workloads and checks recorded acceptances. To replay Lean
itself and repeat the native measurements, use a separate checkout
and a new work directory. Review the submissions first, including any
flags from inspect_study. Keep the pilot data, the session archives
and the frozen manifest. Move the published replay directory aside
because the script skips completed sessions.

```sh
export W=$(mktemp -d)
mv data/replay "$W/published-replay"
python3 reserve.py
python3 effort.py
python3 choices.py
python3 evaluate.py place
python3 evaluate.py time
python3 known.py
python3 copy_probe.py
python3 results.py
python3 delivery.py
python3 placement_review.py
python3 ordering.py
python3 curves.py
python3 audit_study.py --local
```

Allow roughly 10 GiB of scratch space. The last audit also checks
actual binary hashes. Timing records will change. Held-out timing
uses one physical core with its sibling left unused by this study.
Run without other load. The measured clock region surrounds target.
Allocation, filtering, summation, queue processing and final result
construction inside the worker count. Input creation, checksum and
the caller's final release of the result and any snapshot are outside.
The independent oracle checks consumed results, including snapshots
where required. Compact class numbers pair unique and retained
inputs in order of sparse, random half, clustered half, dense and
short half. See the [queue driver](fifo/Main.lean) for its four classes.

[Replay](data/replay/) records the hash of each source, generated
C, reserve driver and first executable, the externally checked
dependency and axiom reports where proved, and the actual linked
functions. The [fingerprint](workers.py) includes names and
normalised disassembly of surviving Solution functions. Names,
cold helpers and equivalent instruction differences can split similar
workers. Different proof terms can yield the same executable worker.
This is a code diversity proxy. One explicit inline, submission 8
in 1A compaction, absorbed the wrapper in Pilot.trial. Its inspected
driver hash is pinned separately in [reserve.py](reserve.py). The
start clock precedes the size guard and pairLoop, both paths join
the stop clock before consume. Its fingerprint includes the enclosing
trial and pairLoop. It never became a nominee.

The timed binaries are hashed again before evaluation. Pad zero and
three additional matched linker pads vary code placement for every
nomination. [Placement records](data/placements.json.gz) include all
addresses, sizes and separate diagnostic output capacities. Use
`evaluate.packed("reserve")` for shuffled raw pairs, seeds and
sibling counters and `evaluate.packed("known")` for the separate pilot
comparison. [Ratios](data/ratios.csv) include the interquartile range
of per-pair geometric means. The score instead aggregates per-class
medians. [Checkpoints](data/checkpoints.csv) includes the first-pad
retrospective minimum among measured eligible submissions. The
[aggregate](data/aggregate.csv) gives conditional medians and coverage.
In [counts](data/counts.csv), bands are descriptive. Start at the
fastest first-placement score and group until the next score exceeds
the band's first by 5%, then repeat. This is not a statistical test.

To inspect the three linked workers discussed in the report, after
replay run

```sh
objdump -d -Mintel --disassemble=l_block___redArg "$W/scored/1Ccompact-30/bench"
objdump -d -Mintel --disassemble=l_compact___redArg "$W/scored/1Dcompact-9/bench"
objdump -d -Mintel --disassemble=l_fast "$W/scored/3Cfifo-61/bench"
cmp "$W/scored/2Bcompact-9/Solution.c" "$W/scored/3Ccompact-5/Solution.c"
```

The supplemental [command cuts](data/command-cuts.csv) use the
training choice at prefixes costing at most 10, 30, 60 or 120 summed
seconds of recorded submission steps, including failures. Use pad
zero for consistency. Carry the last eligible choice if the entire
session costs less. This counterfactual omits the cost between
submissions and cannot replace the elapsed-time analysis. In
[deliveries](data/deliveries.csv), firstVerifiedWorker looks up the
first successful proof for the final worker fingerprint, including
a later proof if one exists for a tested choice. Earlier checkpoints
never inherit it.
