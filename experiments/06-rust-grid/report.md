# Experiment 06 — Matched Lean and Rust activity grid

## 06.1 — Pin behaviour before comparing implementations

Can a different service reproduce the grid's outputs on the wire, including
inputs outside the old timing generator? We expected the old digest checks
to survive, but needed an explicit empty scan and independent decoding.

Run `python3 corpus.py` here and `python3 ../05-activity-grid/verify.py`
for the archived batch regression. [Cases](cases.jsonl) contain width,
query count, starting column, caller and hex packets. Integers are exact
unsigned values. Parse them without a floating-point intermediate.
The expected triple contains six steps, saved grids and the digest.
Each step contains acceptance, the old sample, all row-major cells, row
sums and rectangle sums, in that order. The two audit grids precede
intervals 0 and 2. See [commitments](NOTES.md) for domains and fresh cases.

[Python](../05-activity-grid/verify.py) now decodes bytes and increments a
set of active positions, including an explicit empty set for stride zero.
The [check](Check.lean.in) takes Experiment 05's boxed reference body,
substitutes the original logical ID lists for schedule generation and
separately checks the Lean wire decoder against those lists. [Generation](corpus.py)
uses seven fixed streams and ten seeded fragment interleavings, including
retransmissions, invalid suffixes and a maximum UInt32 ID.

All 102 interval traces agreed, including saturation and wraparound.
All 22,400 prior batch checksums still pass. Python rejected six malformed
framing cases outside Lean's trusted framing domain. This establishes a
common executable check. It gives no proof about the decoder or future
ports. Reuse these cases before timing either Rust service.

## 06.2 — Does the Rust reduction leave an opportunity?

Run `python3 builds.py reduction`, `cargo test --release --locked` and
`python3 reductions.py`. Use `--analyse` on the latter for stored samples.
The [Rust library](src/reduction.rs) has no native dependencies. The
[ABI wrappers](abi.rs) belong to the [separate driver](harness.c).
We compiled [the old C kernels](../04-efficient-primitives/reduce.c)
with leanc O3 and the Rust wrappers with rustc O3, one codegen unit and
panic abort. GCC linked both with a generated placement script and no LTO.
See [host](data/machine.txt), [linked addresses and hashes](data/placement.csv),
[batches](data/reductions.csv) and [ratios](data/reduction-summary.csv).
Assembly and abi.ll are under `../../.lake/rust06`.

The driver starts from a 64-byte boundary, shifts by 0, 8 or 1 byte and
writes identical values at equal row pitch. Offset 1 uses only byte paths.
Only offset 0 qualifies for aligned C. Inputs range from 31 to 1,048,576
words. We fill roughly 512 KiB of rows or one larger row and check each
before timing one or eight reductions per row. Each measured call includes
one indirect call and result accumulation. Packet preparation is excluded.
The byte API rejects partial words. The timed wrapper takes whole word
counts, so the compiler can remove the remainder check. The negative
control calls the identical general C entry under another label.

| 4095 words, eight reads, offset 0 | General C ns | Aligned C ns | Rust words ns | Rust bytes ns |
| --- | ---: | ---: | ---: | ---: |
| Vector loop 48 bytes into block | 420.9 | 420.8 | 420.9 | 420.9 |
| Vector loop 16 bytes into block | 217.8 | 217.0 | 218.5 | 218.1 |

Both Rust loops and general C use movdqu and paddq with a scalar tail,
109 bytes each, with no calls or per-word bounds failure path. Aligned
C uses memory operands and 101 bytes. Across the 24 typed and 36 byte
contrasts against general C, 16 and 27 respectively fell wholly inside
the 5% band. The rest were unresolved. Only two short aligned C cases
were materially slower. No consistent Rust-specific gap justified explicit
SIMD. Moving the same instruction sequence again changed time substantially.

[Cargo trials](data/reduction-cargo.csv) took 69 ms clean, 12 ms cached
and 35 ms after replacing copied/fold with an equivalent closure. These
are medians of five temporary release builds, with opt-level 3, no incremental
cache and stable dependencies. The runner retains verbose logs in scratch.

**Verification feasibility.** [Tool output](data/feasibility.txt) records
that Miri was unavailable on pinned Rust 1.99.1 and cargo-kani was absent.
`cargo +nightly miri test --locked --offline` passed the wrapping, partial
word and [valid raw pointer tests](tests/abi.rs) on the installed nightly.
This is dynamic evidence on a different compiler. Experiment 08 could
relate the safe fold to the Lean wrapping row sum. Memory validity, length,
alignment and the actual compiled boundary remain separate obligations.
