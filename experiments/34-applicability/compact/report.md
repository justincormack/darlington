# A · Replace the masked prefix store

**Aim.** Establish whether write permissions and storage layout distinguish
safe applications and whether the change in cost depends on the caller.

**Method.** Rebuild the strict and packed workers from the [Experiment 29
manifest](../../29-portable-verification/compact/data/manifest.json).
[build.py](build.py) requires the two unrenamed Rust objects to match
Experiment 29 byte for byte, renames their exported symbols and links both
with [one C caller](caller.c). The two links differ by 32 bytes of entry
padding. Each call prepares the disjoint input and output once and repeats
the same worker. Include initialisation and checksum in each batch. The
caller only observes the returned prefix, count and modular sum.

[Raw pairs](pilot.csv) · [medians and tests](pilot.txt) ·
[hashes, clocks, addresses, toolchains and Lean audit](builds.json)

| Profile | Input | Full / strict, link 0 | Full / strict, link 32 |
| --- | --- | --- | --- |
| 0 | 32,768–32,799 words, mixed | 0.337 / 0.341 | 0.346 / 0.338 |
| 1 | 12 words, mixed | 1.000 / 0.973 | 0.943 / 0.880 |
| 2 | 32,768–32,799 words, about 97% retained | 0.323 / 0.349 | 0.326 / 0.349 |

Each entry gives medians for seeds 418 and 589, each with one warm-up
pair then nine pairs in random order on CPU 3. No user, nice or system
tick observed on sibling 11 over recorded pairs. Ratios use each pair's
batch time. Calls reuse hot buffers.

**Decision.** Qualifies by the registered workload contrast on both links.
Large calls gained over 65%. The 12-word input never enters the unrolled
16-word vector body. Timing changes there depend on placement and cannot
be credited to full-width stores. Do not use these timings as reserve evidence.

**Scope of assurance.** [View.lean](View.lean) extends the inherited table
argument, checking both actual linked tables at each placement. For each
four-word step it proves equality of kept words, the two Step contracts
(including the sum), room in the output view and no overwrite of unread
input if output starts no later than input or entirely after it. Assume
valid word-addressed views, permission over the whole output view, prefix
observation only, and load before store. Native pointers, tail, loop
composition and setup remain outside the Lean proof. We reran the
[Experiment 29 block checker](../../29-portable-verification/compact/blocks.py)
on all four linked bodies, inheriting its trusted decoder, register
interpretations and boundaries.

[Native tests](pilot.py) checked count, sum and every output word on 2,352
length, mask and offset combinations per worker per placement. The
read-only suffix test passed with the strict worker and faulted as expected
for the full store on both links. [Overlap tests](overlap.txt) passed for
same-address and two-word-left output. With 16 evens followed by 16 odds and
output 16 words to the right, strict returned 16 words and sum 256. The full
store overwrote four unread odds, returning 12 words and sum 240.

**Reproduction and effort.** From this directory, on x86-64-v3 Linux with
the pinned Rust and Lean, GCC, Python, Capstone and pyelftools, run

```sh
taskset -c 3 python3 build.py
python3 overlap.py
python3 pilot.py
```

The last command replaces pilot.csv. The two shared libraries export
`uint64_t runA(int fast, int profile, uint64_t seed, int reps)` for later
scoring. Use 0 for strict and 1 for full. The 18:55–18:58 UTC pilot session
used one worker pair and one timed run, then extended proof and overlap
checks and verified unchanged link hashes. Historical Experiment 29
authoring time is excluded.
