# Experiment 04 — Efficient primitives, storage and alignment

## 1. Which scalar idioms survive lowering?

We expected fixed-width shifts and arithmetic to stay scalar, counting to
depend on the target and wide multiplication to need a native control.
Run `python3 measure.py && python3 unitcost.py` here. See [Lean](Ops.lean),
[proofs](Identities.lean), [controls](builtins.c), [driver](ops_main.c),
[host](data/host.txt), [batches](data/instructions.csv) and
[summary](data/instructions-summary.csv). Scratch outputs live under
`../../.lake/primitives`. Inspect Ops.ir, Ops.c, opsO3-wide_fix.asm and
`objdump -d --disassemble=l_clzLib___redArg opsO3` there.

A Lean main enters the C driver once, outside timing. All measured functions
use direct out-of-line calls from C in separate translation units without LTO.
The driver shuffles functions in each round and checks every result on 100
edge pairs, 192 powers and neighbours, and 8,192 seeded pairs before sampling.
It consumes both product halves. Times include calls and checksum reduction.
The slow cpop gets one pass per batch, others eight. The first five rounds
warm up and screen, the last nine supply medians and second/eighth order
statistics. Separate target builds run sequentially. Tiny differences near
the call cost are inconclusive.

| Operation | O3 readable or library ns | Fixed O1 / O3 ns | O3 C ns | Lowering |
| --- | ---: | ---: | ---: | --- |
| Rotate variable | 294 | 1.02 / 1.05 | 1.05 | rol with count register |
| Rotate 13 | 242 | 1.02 / 1.02 | 1.05 | immediate rol |
| CLZ | Nat 36.7, BitVec 38.1 | 2.20 / 2.12 | 1.05 | spread bits then count, C uses bsr |
| Population | loop 45.9, cpop 1019 | 1.61 / 1.23 | 1.43 | masks, shifts and multiply |
| Saturating add | 120 | 1.02 / 1.02 | 1.04 | add and conditional move |
| Wide product | 196 | 6.19 / 5.27 | 5.24 | several multiplies at O1, one mul at O3 |

The IR preserves UInt64 operations in rotFix. In the library path it converts
to BitVec and Nat, with calls and large-natural conversions still visible
after linking. The clz simplification **does** fire, but clzFast still goes
through natural numbers. No dedicated UInt64 wide product or saturation
operation was found in Init. The runner checks for out-of-line dependencies
in four scalar bodies. Adding only `-mpopcnt` at O3 turns both population
counts into popcnt and shortens fixed CLZ to 1.26 ns. Prefer ordinary
fixed-width Lean for rotation and saturation, and check the target for count
operations. The C zero guard is essential. A native CLZ is worth testing in
a real loop. A single multiply still allocates a Lean constructor with two
unboxed fields. C returning both halves directly costs 1.08 ns. These numbers
do not measure a per-element Lean-to-C bridge.

[Build samples](data/instructions-build.csv) separate emission (183 ms), O3
compilation (124 ms for Ops.c, 63 ms for builtins.c), driver and link.
[Isolated exports](data/unit-cost.csv) with necessary helpers took 120–136 ms
to emit and 66–75 ms to compile at O3 across three-run medians including startup.
Checking the two theorems with cached Ops took 255 ms median including Std.
Constant rotation used simplification and bv_decide. Saturation initially
failed until both UInt64 bounds were given to omega. Discovery time was
unmetered. Dynamic rotation, spread/count and the product decomposition have
differential evidence only. The library CLZ theorem covers its own rewrite.
None of these proofs covers Clang or the ABI.

## 2. Can changing storage remove the dense reversal?

Predict that a flat payload will remove the expense of releasing overwritten
elements. Byte assembly might consume the saving. Run `python3 storage.py`
here, or add `--analyse` for existing [samples](data/storage.csv).
[Template](Layout.lean.in), [driver](Storage.lean.in), [codec](Codec.lean),
[native control](access.c), [builds](data/storage-build.csv),
[probes](data/storage-copies.csv) and [paired ratios](data/storage-summary.csv)
use the same machine and sampling rule as Experiment 03. The scratch directory
contains Storage.lean, Storage.ir, Storage.c and storageO3-l_*_current.asm.

Init and lean.h expose scalar byte and float arrays. We found no corresponding
UInt64Array. ByteArray.toUInt64LE! expects a whole eight-byte input. FloatArray
with ofBits/toBits looked attractive but **failed**. At index zero the input
0xffffffffffffffff read back as 0x7ff8000000000000, a canonical NaN, and the
increment failed to wrap. The runner preserves this [counterexample](data/float-counterexample.txt)
and excludes Bits from performance claims.

For 32,768 words we used Experiment 03's positive strides and range loop shape,
the same LCG and polynomial digest, and a common runtime harness with the choice
outside each traversal. Both arrays remain live through both summaries when
required. The consuming dispose call marks final release. Earlier deaths are
charged where they occur, including conversion and snapshot release. The total
starts at production and ends after disposal. Each batch checks both digests.
Separate tests cover empty, first, last, wraparound, neighbours and original
preservation. [Proofs](CodecProof.lean) establish the eight-byte expression's
round trip and final byte bound. The schedule still requires distinct in-bounds
indices. The array loops and external ABI have test coverage only.

| Early current | Build µs | Summaries µs | Release µs | Sparse update / total µs | Dense update / total µs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Boxed | 270 | 59 | 76 | 12 / 425 | 179 / 586 |
| Lean bytes | 457 | 361 | 0.06 | 20 / 841 | 315 / 1141 |
| Native words | 210 | 85 | 0.05 | 4.6 / 296 | 73 / 369 |
| Convert then native | 381 | 80 | 0.07 | 4.6 / 468 | 73 / 534 |

First three columns use dense medians. With current and a required original,
dense boxed update drops from 179 to 115 µs and final release rises to 147 µs.
Native packed update goes from 73 to 77 µs. The reversal disappears. Across
all three layouts the first shared write takes the copy path once, moving
262,144 payload bytes by size. Early current takes it zero times. Boxed stores
add a UInt64 constructor per word (8 bytes of value plus header, beyond the
8-byte pointer slot), retain elements on copying and decrement the replaced
value. Packed copies contain only data. These are layout counts, excluding
allocator rounding. The packed loops have no small-object allocator call.
Ordinary byte writes still have eight set sites with bounds and exclusivity
checks. The native path uses checked word offsets, memcpy and runtime
copy-on-write, with a unique preallocated append requirement. It assumes
little-endian hardware. No typed or aligned pointer is required.

Direct native production gives total ratios of 0.699 [0.684, 0.718] sparse
and 0.632 [0.607, 0.641] dense versus boxed. Packing an existing array changes
these to 1.100 and 0.911. Changing current to snapshot on direct native inputs
has little whole-pipeline effect. Prefer a packed producer when efficient word
access is available. Allocation, locality and instruction changes co-vary,
so the ratios do not isolate destruction alone. Next test a contiguous
reduction over these bytes before imposing an alignment requirement.

## 3. Does alignment justify changing a producer?

We expected a possible gain in a vector reduction and an upfront cost to
copying. Run `python3 alignment.py && python3 reuse.py` here. The first
script also supports `--analyse`. Inspect Alignment.ir, Alignment.c, O3.ll
and rowsO3-{general,aligned,checked}.asm under `../../.lake/primitives`.
See [proofs](Slices.lean), [producer](Alignment.lean), [driver](rows.c),
[reduction](reduce.c), [builds](data/alignment-build.csv), [samples](data/alignment.csv)
and [ratios](data/alignment-summary.csv).

Use four rows of 32, 31 or 32,771 little-endian UInt64s. The consumer sums
modulo 2⁶⁴ so the backend can vectorise. This differs from the previous
order-sensitive digest. Lean computes the expected sum during generation.
Timing starts with an existing ByteArray and includes any new allocation,
copy, padding, tails, traversal and free. Each repeat invokes a separate
translation unit. Every batch checks all words through the sum. The scalar
and vector loops use memcpy so the general path is legal at byte offset 1.

**Guarantee.** Lean passes a borrowed object to one synchronous call. Its
payload via lean_sarray_cptr measured 8 modulo 16 here. Neither the object's
address nor an observed residue guarantees future payload alignment after
a copy or growth. Checked access tests each actual row pointer once before
reuse. The native control allocates a separate 16-aligned base via
posix_memalign. Rounding the stride up to a multiple of 16 costs eight bytes
per odd row, including the last. Only that unshifted padded layout uses the
unconditional assumption. Fresh allocations establish the base anew and no
pointer survives free. The proofs cover offsets, nested slices and the
even-word rule, plus a separate length bound. C limits n before multiplying,
checks the source length and reserves four full strides plus any prefix.
Offsets 1 and 8 lose alignment on every padded row. The Lean proofs do not
certify the allocator or C implementation.

**Lowering.** Slices took 170 ms to check including startup. Lean IR and C
pass a ByteArray without a payload alignment annotation. The native assumption
becomes llvm.assume and changes O3 vector loads from align 1 to align 16.
Generic x86-64 uses movdqu followed by paddq versus memory operands to paddq.
The check masks four low bits and branches to one of two loops. Both O1
loops use scalar adds. For long padded rows, established/general O1 loop
ratios were 0.994 and 1.004 at one and eight passes.

| Four rows of 32,771 at O3 | Aligned rows | One pass total µs | Eight passes total µs |
| --- | ---: | ---: | ---: |
| Borrowed general | 2 | 13.53 | 107.41 |
| Borrowed checked | 2 | 10.70 | 84.14 |
| Tight copy checked | 2 | 29.15 | 100.37 |
| Padded general | 4 | 31.60 | 125.07 |
| Padded checked | 4 | 26.69 | 74.55 |
| Padded known | 4 | 26.66 | 74.54 |
| Offset 1 checked | 0 | 31.66 | 125.38 |
| Offset 8 checked | 0 | 31.60 | 127.02 |

At identical padded layout the O3 known/general loop ratios were 0.633
[0.630, 0.638] and 0.528 [0.513, 0.531]. The ~18 µs construction cost
changes the decision. Checking the borrowed input won at one pass. Three
[fresh runs](data/reuse.csv) put padded known at 2.50–2.52 times borrowed
checked for one pass and 0.915–0.920 for eight ([paired results](data/reuse-summary.csv)).
These are endpoints, not a measured crossover. For 32 words the original
buffer had no aligned rows and checking had negligible effect. For 31 words
checking the original broke even at one pass and saved about 8% at eight.
Keep a general path for arbitrary slices. Reconsider padding when the
producer can supply it or when reuse is known.

## What to carry forward

Use fixed-width rotation, count and saturation idioms with targeted checks.
Keep the packed layout conditional on producer cost and word access.
Carry alignment through slices only while the base guarantee holds. The
remaining questions concern combinations in a real pipeline, particularly
whether a direct producer can avoid the repacking cost and whether maintenance
of range and slice proofs stays cheap as requirements change. See the [activity grid plan](../../experiment-05-activity-grid.md).

[Experiment 05's placement control](../05-activity-grid/report.md#control-for-code-placement)
found large timing differences when the same reduction instructions moved.
The alignment timings above describe those particular linked binaries.
Attributing the whole difference to the payload guarantee remains open.
