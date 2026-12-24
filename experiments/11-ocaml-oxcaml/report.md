# Experiment 11 — Keeping grid optimisations across OCaml interfaces

[Plan](../../experiment-11-ocaml-oxcaml.md) · [Initial predictions](NOTES.md) · [Data](data)

**The main benefit of OxCaml here was what a module could promise.**
Ordinary OCaml handled packed data and private mutation. OxCaml could
also return a full-width word without a box, prevent a local view
escaping, and reject use of an old handle. The compiler profile had a
larger effect on speed than those interface changes. The [reserved
comparison](#reserved-comparison) kept the compiler fixed for the
extension test.

## 11.1 — Can both toolchains run the same service?

Yes. We built the portable [grid](grid.ml) and [driver](driver.ml) unchanged
with upstream OCaml 5.4.0 (A, classic backend) and OxCaml 5.4.0-ox9
(B, Flambda 2). C denotes a source change on the OxCaml switch.
The [build hashes](data/service-build.csv) match across A and B for
each input source set. Each normal binary matched its own extra
Cmm/assembly emission build byte for byte. We inspect the timed executable
with objdump regardless. Default minor heaps differ fourfold (262,144
vs 1,048,576 words), and space overhead is 120 vs 80. B/A includes
the runtime, libraries and those defaults.

[Probes](data/probes.csv) and [errors](data/diagnostics.txt) show that
OxCaml accepts unboxed words and arrays, local and unique parameters
and both allocation checks under the default extension settings.
All eight deliberate mistakes failed there. Upstream accepts both
allocation annotations even on a returning allocation. Upstream also
supports packed Bigarray. A stack argument in tail position and an
already aliased payload in a unique record failed on OxCaml, so test
the actual caller and the payload separately.

### Contract and checks

Both variants copy incoming packets into six reusable slots and retain
the first delivery with one copy of its bytes before refill. The occupied
length controls decoding even when a slot shrinks. Pair reads two ranges
directly. Material creates an ID array per interval. Both use the same
structural error precedence, validate before writing, skip duplicate
increments with fresh marks and specialise stride one. IDs are unsigned
32-bit values in 63-bit ints. Saturation checks the all-ones word, and
sums and digest wrap in 64 bits. The checkpoint variant transfers an
existing initial grid through opaque identity as in Rust.

Each of eight combinations passed [7,505 batches](data/service-tests.csv)
including 14 structural errors and 17 complete Python traces from each
producer. The Lean oracle covers the model. These are differential tests
of the compiled implementations. Separate event builds matched validation,
traversal and first writes on 39,019 accepted and 5,897 rejected external
intervals per path. Rejections made no writes. Swapping update traversals
passed the output checks but broke 916 event sequences. Keep this extra
check when changing the consumer.

### Six development workloads

Mean of case medians in milliseconds per stream, 16-stream batches,
Early caller. The [paired ratios](data/service-mix.csv) use within-round
means so may differ slightly from dividing the displayed times.

| Default native build | Boxed material | Boxed pair | Bigarray material | Bigarray pair |
|---|---:|---:|---:|---:|
| A | 2.407 | 2.232 | 1.103 | 0.922 |
| B | 2.366 | 2.176 | 1.679 | 1.504 |

Use packed pair as the reference in both arms. Packing storage alone
does not guarantee cheap reads. On the dense scheduled case it allocated
97,244 OCaml words in A and 1,857,796 in B, plus 262,080 external bytes
in each. In the linked A Grid.sum (0x6d8a0, 128 bytes) the checked load
feeds an add. B Grid.sum (0xa39f0, 202 bytes) calls Cells.get inside the
loop and reads the result at offset 8. The B Cmm application at
grid.ml line 123 agrees. Add an OxCaml -O3 control before testing a
result convention. Otherwise a per-word box could obscure a per-call box.

## Reproduction and measurement

Run from this directory. With opam installed on a fresh account,
`sh setup.sh` restores both frozen switches. Leave any system compiler
alone. Native builds use explicit opam switches, safe access, one domain
and the bundled Unix library. No Dune project is needed. The oracle also
uses the repo's pinned Lean and Lake. See [host](data/host.txt),
[compiler configs](data/compilers.txt) and the commands in [service.py](service.py).

```sh
sh environment.sh
python3 probes.py
python3 service.py
python3 replay11.py
python3 measure11.py service
```

Builds go to `../../.lake/ocaml11/LABEL/` with linked `asm` and
`grid.cmm` for normal services. Clean wall times include opam launches.
In each case shuffle implementations within 14 rounds on CPU 4,
drop five warmups and report the median with second and eighth order
statistics for paired ratios. These bands describe variation within a
run. Per-stage CPU files include the sibling (cpu12). Report both
single and batched times. Clock reads use Unix.gettimeofday, so short
individual measurements have microsecond resolution. Parsing and fixture
generation are outside the clock. Charge initialisation, receive, updates,
snapshots, queries and observation. Check the digest of every batch.

Separate 64-stream runs subtract an empty driver from minor + major
− promoted words. GC files include collections, a process heap high
water mark and a timed final major collection outside the batch. This
does not measure peak live data or include external Bigarray storage.
Use `python3 measure11.py service --analyse` to recompute summaries
from counters and raw times without rebuilding.

## 11.2 — Which boundary causes boxing?

Run `python3 kernels.py` and `python3 stages.py storage` after 11.1.
Both accept `--analyse`. B3 and C3 mean the same OxCaml switch with
-O3 throughout. C adds [unboxed results](raw.mli) alongside the
[portable signatures](reductions.mli). The portable drivers in A and B
have identical source hashes. Each kernel checks lengths 0–129 at eight
offsets against a closed-form wrapping sum. The timed case sums 32,768
high-bit words 32 times per sample, checks its digest and repeats outside
timing for allocation. Writes complement each word and check the
restored sum and alternating first word.

| Bigarray operation | Allocated words per pass at 1 / 64 / 4,096 calls | ns/word at 4,096 |
|---|---:|---:|
| A opaque int64 | 6 / 195 / 12,291 | 0.819 |
| A opaque 8-byte slot | 6 / 6 / 6 | 0.876 |
| C3 opaque int64 | 6 / 195 / 12,291 | 0.806 |
| C3 opaque 8-byte slot | 6 / 6 / 6 | 0.834 |
| C3 opaque int64_u result | 3 / 3 / 3 | 0.723 |
| C3 unboxed recursion and result | 3 / 3 / 3 | 0.632 |
| C3 fused nested loops | 3 / 192 / 12,288 | 0.683 |

The final boxed answer costs three words. A direct single loop costs
three words and 0.552 ns/word in A, three and 0.515 in B3. The B
default costs another three words per read (98,307 total), and six
per complemented cell plus the last read. B3 inlines access, removing
that cost. A and B3 boxed arrays allocate three words per overwritten
cell even when reading an existing box is cheap. With distinct boxes
they use a pointer plus three words per cell, versus eight payload
bytes for Bigarray (external), Bytes and [flat](flat.ml) (both managed).
The portable slot changes the API, adds a store/load and costs three
words once per pass. Fusing a nested loop eliminated intermediate
allocation in A, yet B3 still boxed at group boundaries. Keep the simple
single loop when the caller can absorb it.

Check `kernel-C3-packed/asm` and `kernel.cmm`. The opaque module loads
feed caml_apply3 for int64 and caml_apply3_RI for int64_u. In Raw.boundary
at 0xa75c0 the range check precedes a scalar load, add into %rax and a
return without a result block. Reductions.sum builds an int64 block.
The [script](kernels.py) checks the caller's module reference and apply
call because a direct call search also matched runtime stubs. All linked
[hash pairs](data/kernel-build.csv) agreed. [Kernel medians](data/kernel-summary.csv)
are diagnostic, with cpu12 idle 95% of sampled ticks. Treat fine timing
differences as provisional. Allocation slopes were the decision criterion.

[Whole streams](data/storage-cases.csv) passed the same [checks](data/storage-tests.csv).
Mean sustained Bigarray time fell from 1.464 ms in B to 0.509 ms in
B3. The dense scheduled case fell from 1,857,796 to 441 managed words.
Bytes cost 14% more time in A and 20% more in B3 than Bigarray.
C3 flat averaged a paired 0.984× B3, winning both query-free scans
but losing sparse distinct by 11% on case medians. Keep Bigarray and
-O3 as the OxCaml control for the following pieces. The largest change
here required only a compiler flag. Reserve the unboxed result for the
maintenance test with a real module boundary.

## 11.3 — Can an independent decoder retain a temporary?

Run `python3 clients.py` and `python3 stages.py views`.
We placed the second traversal behind [Window](window.mli), compiled
opaque, and kept the validation pass and marks unchanged. A and B3
use the same ordinary record. C3 changes its parameter mode to local
and forces the three-field record into the caller's region. The trailing
unit in the caller keeps the argument out of tail position.

[Separate clients](data/view-clients.csv) saved a closure, replaced A with B
in the same slot, then called it. Both ordinary interfaces allowed
caching the record or extracting the bytes and returned 66 (B).
C rejected both, yet allowed retaining the decoded scalar or a copy
(65). Declaring the bytes field global restored the extraction bug.
A scalar-only fold in both languages prevents obtaining bytes from the
callback, at the price of changing what the observer can do. None of
these experiments rules out mutations through other aliases.

There was a real integration cost. Even the valid scalar client failed
with Bytes.get_uint8 because its argument must be global. See the
[diagnostics](data/view-clients.txt). A local signature for the existing
checked byte primitive repaired it. [Window](window.ml) uses the same
approach for checked native-endian 32-bit reads with a little-endian
guard in all three arms. The builtin's synchronous, non-retaining
behaviour is trusted. No packet buffer moves onto the stack.

| Equal work, Early | A | B3 | C3 |
|---|---:|---:|---:|
| Extra managed words for 12 views / 8 views | 48 / 32 | 48 / 32 | 0 / 0 |
| Sustained time relative to own compiler's direct pair | 0.932 | 1.016 | 1.012 |
| Linked update_packet / Window.update bytes | 122 / 321 | 138 / 377 | 174 / 377 |

Cmm at generated grid.ml line 96 changes from alloc to alloc_local.
The record still exists. Each one needs four words including its header.
The two balanced cases retain 3,942 and 46,178 first-delivery bytes
respectively, beyond 7,884 and 92,360 bytes received. In the second
case unequal splits move the retained copy between 11,546 and 80,814
bytes. Locality saves none of that traffic. See [cases](data/views-cases.csv),
[ratios](data/views-mix.csv) and [oracle checks](data/views-tests.csv).

Keep direct traversal for the simple service. In a separate consumer,
locality enforces useful obligations with similar observed throughput.
The A view also changes the byte accessor and call boundary, so its
timing difference cannot establish a benefit from allocating records.
Test the same distinction between wrapper and storage for grid ownership.

## 11.4 — Who can reuse a previous grid?

Run `python3 owner.py` and `python3 stages.py owners`. In the
[separate client](owner.py), an abstract type alone hid the storage
but allowed reading the old handle after a step (8 instead of 7),
updating twice (9) or retaining a closure (8). A portable scoped API
passed only the old and new numbers, safely giving 7 but losing the
ability to step an arbitrary handle. A unique argument and result
allowed reading the successor and rejected all three stale uses.
See [outcomes](data/handles.csv) and [compiler errors](data/handles.txt).

Array1.init can produce a unique payload. Our direct set followed by
returning that payload as unique failed, even for initialisation.
The [stream implementation](policies.py) instead consumes a unique
abstract handle whose Bigarray field is explicitly aliased. It creates
the grid privately and passes that same storage through each advance.
The mode governs the handle. Encapsulation and correct snapshot policy
still govern the bytes. Adding a public wrap operation to the small
API let the independent alias see 8 even under uniqueness.

All [service checks](data/owners-tests.csv) passed. Separate
[snapshot builds](data/snapshots.csv) additionally read all cells of
60 original grids per implementation via the opaque observer after
updating. At width 2,305 the grid occupies 147,520 external bytes.
Early needs only one live grid. The unnecessary retention variant
and Required each copy 885,120 bytes per stream, including rejected
intervals. Reusing one destination cuts six destination allocations to
one, still copying six grids. Audit copies 295,040 bytes and retains
both archives alongside the grid. Unreachable payloads awaiting collection
may increase actual residency.

| 16-stream median µs/stream, scan / mixed | A | B3 |
|---|---:|---:|
| Early, sample first | 153 / 329 | 165 / 183 |
| Early, retain through update | 266 / 419 | 170 / 248 |
| Required, fresh destinations | 262 / 421 | 170 / 244 |
| Required, one reusable destination | 207 / 349 | 225 / 201 |

[Raw observations](data/owners.csv) include a reversal for B3 Required.
A 64-stream scan with scratch triggered no minor collection and still
had a 0.76 ms final drain, versus one and 1.74 ms with fresh destinations.
GC counts alone do not explain the reversal. Retain both policies for
the final test. The B3 and C3 consuming versions allocated identical
managed words (464 on Early scan, versus 441 direct). Extracting
`.text` via `objcopy -j .text -O binary` on their timed executables
gave the same SHA-256
`4ab23e49b99a5d6de53ebbde32be8c04c9bc1c1d5d972e948f5790e23e4dbd23`.
The consuming annotation added protection without changing those
instructions. The handle API itself has a cost.

## 11.5 — What survived the edit?

Run `python3 stages.py edits`, `python3 check11.py` and
`python3 placement.py`. The [edit](interface11.py) moves partial sums
and the view consumer behind opaque interfaces. A callback consumes the
fragment length immediately. The changed lifetime variant retains every
accepted fragment from the update traversal through the next stream
boundary. It copies the used prefix into a new byte string. Bytes.sub
required a global argument on this switch, so all three implementations
use create and blit. [Refill checks](refill.ml) reused a slot 100 times
with alternating lengths and overwrote it again before comparing every
logged byte. The ordinary API also permits the broken closure from 11.3.

On dense distinct input retention cost exactly 98,340 additional managed
words in each version. Even a local callback must pay for stable bytes.
On the query-heavy scan, B3 rose from 783 to 1,647 words. The 288
rectangle slices explain the extra 864 words. C3 used 790 words.
Row outputs still need boxes. Linked C3 calls caml_apply3_RI and the
opaque consumer still receives a local record. See [case results](data/edits-cases.csv)
and [replay](data/edits-tests.csv).

[Allocation checks](data/allocation.csv) used -O3 -zero-alloc-check all,
with ordinary and strict annotations on copies of individual functions,
no assumptions. Both accepted the original update loop with preallocated marks, the
slot writer and both unboxed reductions. Both caught a returning box
(24 bytes) and rejected an arbitrary logging callback, even though our
scalar client needs no log allocation. Both also flagged formatting
and constructing an exception on a negative branch. This example did
not distinguish their exception coverage. See [errors](data/allocation.txt).
These checks concern compiled functions with trusted builtins. They do
not bound local stack space, off-heap allocation or the caller's marks.
[Dynamic checks](check11.py) guard observed allocation counts separately.

We shifted linked code with 0, 1 and 5 unused functions and verified
[three Grid.apply addresses](data/layout-build.csv) per variant.
Across these [placements](data/layout-cases.csv), A dense distinct fell
from 2.085–2.094 to 1.832–1.838 ms with the edit. B3 rose from
0.870–0.873 to 0.907–0.911 ms there but fell from 0.538–0.542 to
0.504–0.505 ms on the query case. C3 tracked edited B3 within 1%.
The combined edit includes the checked read and callback. Allocation
savings alone did not predict whole-service time. Freeze the choices
in [NOTES](NOTES.md) and challenge them on untouched cases.

### Maintenance cost

The [edited interface](data/callbacks.csv) still accepted a client
retaining a scalar in all arms. Only C3 rejected the saved descriptor
and extracted bytes. [Six body-only edits](data/rebuild.csv) alternated
a direct callback invocation with a let-bound alias. The consumer's
compiled interface stayed byte-identical. Median compile / relink
times in ms were 28.5 / 136.2 (A), 49.4 / 190.8 (B3) and 48.7 / 192.3
(C3). Single clean [builds](data/edits-build.csv) took 267, 547 and
536 ms respectively. All include opam command startup. These timings
exclude installing switches and discovering the mode and accessor
changes. No attempt was made to estimate developer hours.

## Reserved comparison

The [freeze](data/frozen.csv) preceded all 27 reserved workloads. We
checked the binary identities against replay and the current files.
For each case take the median of nine paired time ratios, then take
the median across cases. Below 1 favours the first implementation.
Wins and losses use a 5% threshold on the 16-stream case ratios.

| Compared with same compiler | Single | 16 streams | Best–worst, 16 | Wins / losses |
|---|---:|---:|---:|---:|
| A edit / direct | 0.962 | 0.955 | 0.895–1.035 | 12 / 0 |
| B3 edit / direct | 0.984 | 0.978 | 0.949–1.018 | 1 / 0 |
| C3 edit / B3 edit | 1.003 | 1.000 | 0.988–1.010 | 0 / 0 |
| A reusable / fresh | 0.989 | 0.987 | 0.856–1.027 | 6 / 0 |
| B3 reusable / fresh | 0.996 | 0.999 | 0.829–1.201 | 5 / 2 |

[All scores](data/score.csv) · [Individual pairs and bands](data/paired.csv) ·
[Raw batches](data/reserved.csv) · [GC runs](data/reserved-gc.csv)

The edited OxCaml implementations tracked each other on both time
scales. The mean of the 27 sustained case medians was 517.55 µs in B3
and 517.58 µs in C3. This supports choosing C3 for the stronger
interface where the client needs it. The B3 edit itself lost 6.6%
on a single Required mixed stream of width 3,072. The comparison
with A includes different compilers, runtime policies and flags.

Reuse changes only Required. Across those nine sustained cases the
median ratio was 0.913 in A and 0.880 in B3. B3 lost 20.1% and 12.6%
on scheduled widths 1,009 and 3,072. Single-stream losses there were
24.7% and 11.1%. We did not change the scores after investigating.

**The run length matters.** A [256-stream diagnostic](data/pressure-summary.csv)
at three linked placements reversed both losses. Reuse ratios were
0.852–0.866 and 0.923–0.932. Those trials also ran a separate allocation
probe with a full collection between rounds. A [continuous rerun](data/continuous-summary.csv)
in fresh processes without forced collections gave 1.237 and 1.129 at
16 streams, then 0.859 and 0.910 at 256. The reversal survived removal
of the probe. Batch size also changes how far the process has warmed up
and how much deferred reclamation falls inside the timing window.
We have not isolated the cause. A follow-up should hold cumulative
work constant, vary reporting windows and trace reclamation of external
buffers before recommending one destination policy.

### Reproducing the last checks

Run the earlier commands in section order, then the following. The
original freeze is retained in commit 3e34722. Rebuilt binaries may
have different hashes. The reserved runner checks their replay identity
and compares source hashes with the freeze. Use `--analyse` on the
three measurement scripts below to read existing raw observations.

```sh
python3 rebuild.py
python3 reserved.py
python3 pressure.py
python3 continuous.py
```

The checked-in evidence is from one x86-64 machine and one compiler
pair. The scripts use the recorded CPU by default and accept BENCH_CPU.
All 24 normal service executables matched their extra emission builds.
The negative examples and differential checks establish scoped results
for these interfaces and inputs. The language comparison leaves
cross-machine portability and a verified implementation correspondence
open.
