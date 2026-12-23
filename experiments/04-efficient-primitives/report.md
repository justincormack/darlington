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
