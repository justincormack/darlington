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
