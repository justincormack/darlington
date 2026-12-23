# Experiment 08 — From packets to atomic grid updates

[Plan](../../experiment-08-rust-correspondence.md) and starting revision
`f1d4eae`. The question is how far the Lean arguments carry through to
the Rust implementation from [07](../07-rust-selection/report.md).
The scope ends at each interval's acceptance decision and cells.

## 08.1 — Ordered decoding

**Aim.** Establish a total wire contract, including malformed input, and
check two ways of implementing it in Lean. The old activity-grid decoder
assumed well-framed packets. Reusing it as an error oracle would have
assumed away part of the question.

[Decode.lean](Decode.lean) uses lists of bytes. The contract filters by
tag, concatenates in arrival order and computes the arithmetic value of
each word. The materialised fold appends decoded IDs and increments counts.
The view fold fills two slots per tag and records overflow. It holds lists
of byte quadruples until observation. These are models of contents. Lean
makes no claim about borrowed storage or allocation.

| Checked statement | Domain and result |
|---|---|
| `chunkSpec`, `fragmentValid` | Exact byte reconstruction, valid tag and complete four-byte groups. An empty packet fails. A tag with an empty body succeeds. |
| `fits`, `exactWord` | All four-byte words. Base-256 decoding agrees with the arithmetic expression, fits UInt32 and has the same value after widening to UInt64. |
| `scheduledValid`, `externalValid` | Six packets require singleton strides. Twelve require sound packets and two fragments per tag. All other counts fail by definition. |
| `appended`, `occupied`, `full` | At every prefix each accumulator represents its tag's subsequence. Twelve insertions with no overflow fill six pairs. |
| `materialSpec`, `borrowSpec`, `sameReports`, `six` | For every wire input, both models agree with the contract on structural rejection or ordered output. Successful external output has six lists, including all duplicates and invalid IDs. |

**Result.** Lean checked the theorems with [the recorded axioms](data/Decode.txt).
The two models share the proved packet framing functions. The independent
grouping folds required prefix invariants and the six-tag counting lemma.
The early Rust overflow check is represented by a sticky error. Equivalence
covers structural rejection, leaving precise diagnostics to 08.3. Index
validity belongs to the next stage. The Rust casts and actual iterator
remain separate correspondence obligations.

**Reproduction and cost.** From this directory run `python3 check.py Decode`.
The [runner](check.py) copies the pinned inputs into private Lake projects
and records file hashes and axiom reports. Three clean checks took a
[median](data/Decode.csv) of 637 ms, immediate cached builds 136 ms,
including Lake startup, excluding project preparation. The one-time
work was 306 lines of definitions, proofs and axiom queries in one
module. No Rust source changes were needed for this piece.

## 08.2 — Once-only updates and atomic rejection

**Aim.** Extend the scheduled-update result to arbitrary reports with
retransmissions. A duplicate violates the old distinctness hypothesis.
It does not invalidate the transformation if later visits are skipped.

[Updates.lean](Updates.lean) uses the saturating `Grid.inc`, `change`,
`copyChange` and [`Grid.remaining`](../05-activity-grid/Grid.lean).
No changes to earlier proofs were needed. The reference applies every
write using the starting value. The alternative checks all bounds before
entering a recursive walk that changes the current cell and records
the position of each write. Its marks are a function from indices to
booleans. There is no claim that these functions have the representation
or cost of Rust's boolean vector.

| Checked statement | Domain and result |
|---|---|
| `member`, `distinct`, `bounded` | Retaining first visits from empty marks preserves membership and bounds, and yields a distinct list. |
| `walkSpec`, `prefixMarks`, `splitWrites` | Marks describe exactly the prefix already visited. The walk implements the first-visit fold. Splitting the input carries the first fragment's marks into the second. |
| `snapshotAt`, `eraseLater`, `accepted` | Each addressed cell ends at the saturating increment of its starting value. Removing duplicate snapshot writes preserves all cells. This discharges the distinct-input requirement of the existing current-value proof. |
| `writesOnce`, `atomic`, `correct` | For every array and ID list, successful writes occur in first-visit order. Any invalid ID gives rejection, the original array and an empty write trace. The two acceptance decisions and outputs agree. |
| `batchCorrect`, `noIntervals`, `sixSteps` | Both model pipelines agree on every packet batch. Malformed packets yield no intervals. External success gives six decisions and intermediate arrays. Both sides share the same scheduled expansion. |

For example, on a single cell starting at zero, visiting index zero twice
naively produces two instead of one. Accepting that prefix prematurely
misses a trailing index one. The proved model rejects the extended list
and accepts the next valid interval from the unchanged state. The checked
examples also show why equal final cells cannot certify zero writes.
A valid increment at saturation emits a write even though the cell stays
at its maximum.

**Result.** The proof needed 218 new lines including executable definitions
and examples. [Three trials](data/Updates.csv) of `python3 check.py Updates`
gave median clean and cached checks of 937 and 136 ms for the combined
project including imports. [Source hashes and axiom reports](data/Updates.txt)
record the checked versions. Only standard Lean axioms appear. The trace
describes logical cell writes in the model. For Rust the next check must
compare actual observations and inspect the validation boundary separately.
