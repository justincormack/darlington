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

## 08.3 — Correspondence with the executing Rust

**Aim.** Determine which mistakes an executable comparison can detect,
how much extra code it takes and how much of the evidence survives a
source edit. The first two pieces prove statements about Lean models.
Here the evidence about Rust comes from running the actual methods.

### What ran

The [Lean executable](Oracle.lean) initialises the grid independently,
runs both model pipelines, checks agreement and emits the materialised
reference result. The [Rust adapter](observe.rs) calls `Grid::decode`,
records ordered IDs or strides, then calls `Grid::apply` and reads every
cell after each interval. It uses three implementations in the pinned
Cargo project with the `selection` feature.

- [Native](../06-rust-grid/src/matched.rs) materialises IDs and uses
  original snapshot values.
- [Owned](../06-rust-grid/src/idiomatic.rs) materialises IDs and marks
  first visits.
- [Borrowed](../06-rust-grid/src/borrowed.rs) traverses fragment views
  and shares the mark loop with Owned.

The sole application change extracted the borrowed iterator into
`positions`. Observation, validation and mutation now use that definition.
Only the test adapter collects the iterator to print it. The adapter runs
in a private copy. Ordinary builds still have no Lean dependency. The
prior Rust benchmark measurements refer to the original source revision.
No speed claim is made for this extraction.

The [runner](compare.py) serialises the same packets as byte lists for
Lean and hex for Rust. The observations use exact integer JSON. It checks
all three implementations against Lean and fails on process errors.

| Input group | Batches | Scope |
|---|---:|---|
| [Experiment 06 corpus](../06-rust-grid/cases.jsonl) | 17 | Original scheduled and interleaved streams, including invalid IDs |
| Bounded enumeration | 7,465 | Width 1, eight initialised cells, interval zero only, five other pairs empty, fixed interleaving |
| Additional valid framing | 5 | Asymmetric words, interleaving, recovery after rejection, saturation and varied scheduled strides |
| Malformed framing | 13 | Counts, scan lengths, tag range, empty packets, all three incomplete tails, multiplicity and simultaneous faults |

For the bounded set, generate every list of length 0 through 4 over
`{0, 1, 2, 7, 8, 0xffffffff}` at every split, including both endpoints.
The sum of `(n+1) * 6^n` is 7,465. This covers a fixed initial grid,
one packet ordering and a small alphabet. It does not exhaust even
all single-word inputs.

**Result.** The three Rust variants agreed with Lean on all 7,500
batches under the specified observations. The 7,487 well-framed
batches gave 44,922 intervals per variant, including 5,896 interval
rejections. All 13 malformed batches were rejected. The separate
[original oracle](../06-rust-grid/corpus.py) still agreed with Python
on the 17 archived cases. Each clean source revision passed another
136 complete service traces covering those 17 cases, direct and
checkpoint sources, and four variants including snapshot reuse.

**Diagnostic exception.** Two doubly malformed batches produced
different first errors. For a third tag-zero packet followed by an
empty packet or an incomplete word, Borrowed returned `fragment counts`.
Both materialised variants returned `empty fragment` or `fragment`,
respectively. The [record](data/comparison.json) preserves all strings.
A caller depending on exact error messages would need a precedence
contract before substituting these decoders.

### Faults and revisions

For each of two source revisions the runner made two faulty private
builds. Counts below are batches that differed from the model. Columns
can overlap. Both revisions gave the same counts.

| Borrowed implementation | Ordered reports | Acceptance | Cell traces | Any |
|---|---:|---:|---:|---:|
| Unmodified | 0 | 0 | 0 | 0 |
| Read second fragment first | 4,307 | 0 | 0 | 4,307 |
| Stop at duplicate and commit the prefix | 0 | 685 | 1,048 | 1,156 |

The first fault changed `[0,1]` into `[1,0]`. Even checking every
grid cell missed every ordering error. The second fault accepted
`[0,0,8]` on an eight-cell grid. Cell zero was already saturated, so the
acceptance bit exposed an error invisible in the cells. Stopping early
can also discard valid suffixes. The second fault changed cells without
changing acceptance in 471 batches. The runner records both minimal
bounded witnesses, including the wire bytes and first post-state.

The equivalent edit replaced the borrowed word conversion closure with
`copied().map(u32::from_le_bytes).map(|x| x as usize)`. The input files,
adapter and proofs needed no repair. The cached Lean binary retained its
hash. The fresh Rust executions and fault injections were repeated.
The edit checks one small change under the same contract. A change to
fragment counts or error semantics would require revisiting the model.

### Cost and assurance

The two executable adapters add 39 Lean and 68 Rust lines. The 232-line
Python driver covers generation, builds, comparison, edits and witnesses.
These source sizes describe one-time work. They do not estimate person-hours.

| Work | Observed wall time |
|---|---:|
| [Lean executable build](data/oracle.csv), median of three clean / cached | 1,738 / 139 ms |
| Rust adapter build, clean / cached / equivalent edit | 390 / 14 / 399 ms |
| Lean model executions and Python parsing of 7,500 outputs | 173 + 53 ms |
| Three Rust implementations and Python comparison of 7,500 outputs | 97 + 114 ms |
| Edited Rust implementations and comparison | 96 + 116 ms |

The [comparison timings](data/comparison.csv) are individual workflow
observations on Linux x86-64, including process startup and output capture.
They exclude case generation, project copies and separate legacy service
tests. They have no precision suitable for comparing languages or compiler
flags. [Lean evidence](data/oracle.txt) and the [comparison record](data/comparison.json)
identify the inputs, versions, binaries, source files and faulty variants.

| Evidence | What it supports | Remaining boundary |
|---|---|---|
| Lean kernel | The statements in 08.1 and 08.2 for arbitrary model inputs | Standard axioms as listed, modelling choices and no refinement proof for the Rust source |
| Safe Rust types | Borrowed slices cannot outlive the immutable backing buffers. The word views have four bytes and require byte alignment. | Rust and library soundness. Lifetimes convey neither arrival order nor atomicity. |
| Source inspection | The borrowed path checks `ids.clone().all(...)` before calling `once`. A failed check returns immediately. Both traversals use immutable slices. | No formal Rust semantics for iterator cloning, indexing, marks or write events. The adapter observes the iterator separately from the update. |
| Executable comparisons | The listed Rust runs agree on rejection or the ordered reports and six acceptance/grid pairs. | Adapters, initialisation, serialisation, compilers, runtime, standard library, sufficient resources and the tested 64-bit target. State comparisons cannot exclude write-then-rollback. |

**Conclusion.** Keep ordered IDs and acceptance as independent checks
through the next application revision. Cell comparisons alone would
lose both kinds of evidence. The smallest useful stronger step would
connect Rust's actual `positions` iterator, including its clone for
validation, to the ordered word sequence. The current proof stops at
model equality. A proof about Rust rejection before writes would also
need the control flow and mutation effects of `apply`. This study gives
no reason to build a general verifier before testing those boundaries.

### Reproduce

Use Python 3.11 or later, the repository Lean pin and the Rust toolchain
in the 06 crate. From this directory the following commands regenerate
the records. Keep Python assertions enabled. No external Rust dependencies
are fetched. Disposable source changes stay under `../../.lake/rust08`.

```sh
python3 check.py Decode
python3 check.py Updates
python3 check.py oracle
python3 ../06-rust-grid/corpus.py
python3 compare.py
(cd ../06-rust-grid && cargo test --release --locked --offline --features selection)
```
