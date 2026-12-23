# Experiment 08 — From borrowed packets to atomic grid updates

[Results and reproduction](experiments/08-rust-correspondence/report.md)

## Aim

How much of the Rust optimisation from [Experiment 07](experiments/07-rust-selection/report.md)
can we justify with existing Lean knowledge, and what work remains to
connect that reasoning to the executing program?

Follow one path from packet bytes to the acceptance decision and complete
grid after each interval. Make three separately committed studies. Each
should record its aim, evidence, limits, costs and implications for the
next piece. Keep ordinary Cargo builds independent of Lean. Defer archive
storage, queries, compiler verification and new performance experiments.

## 08.1 — Do both decoders describe the same reports?

The [old Lean decoder](experiments/05-activity-grid/Reports.lean) assumes
well-framed input. Give the new executable specification a total result
on arbitrary lists of byte strings. Compare two Lean models against a
single wire contract.

- Six one-byte packets denote six scheduled strides, in order. Preserve
  zero as an empty scan. Keep this case as a compatibility check.
- Otherwise require twelve nonempty packets. Each starts with a tag
  from 0 through 5 followed by zero or more complete four-byte words.
  Require exactly two packets per tag. A tag alone is a valid fragment.
- Return six reports in tag order. Within each tag, concatenate the
  fragments in arrival order. Keep every ID, including duplicates and
  out-of-bounds IDs. Decode bytes as unsigned little-endian words
  `b0 + 256*b1 + 65536*b2 + 16777216*b3`. Show the result fits in
  32 bits. Record the lossless conversion to `usize` on the 64-bit target.
- Structural failure rejects the batch before any interval is applied.
  An out-of-bounds ID is an interval decision in 08.2.

Model [materialisation](experiments/06-rust-grid/src/lib.rs) by appending
decoded IDs as packets arrive. Model [borrowing](experiments/06-rust-grid/src/borrowed.rs)
by filling two slots per tag with views of the original bodies, then
reading words on demand. Lean needs the contents and order of the views.
Rust enforces the lifetime of their immutable backing storage.

**Proof target.** For every wire input, observing the views yields the
same ordered reports or structural rejection as materialisation. Relate
both to the contract. Prove the word mapping separately, then maintain a
prefix invariant relating occupied slots to each tag's subsequence.
Twelve insertions into six pairs without overflow fill every slot.
Prove rejection in both directions, including bad lengths, empty packets,
unknown tags and incorrect multiplicities. Avoid sharing a grouping
implementation that makes the main equivalence true by definition.

**Observable errors.** Compare success versus rejection at the service
boundary. Preserve exact diagnostic strings in the test record as a
separate observation. For example, start a twelve-packet batch with
three tag-zero fragments followed by an empty packet. Borrowing detects
the third fragment immediately. Materialisation checks counts at the
end and encounters the empty packet first. Exact diagnostic equivalence
would require a decision about error precedence. Do not change the
service to make that stronger claim pass.

## 08.2 — Does applying the first occurrence preserve the snapshot result?

For an arbitrary starting array of UInt64 cells and arbitrary ID list,
specify an interval result consisting of acceptance and the complete
output array. The reference rejects if any ID is out of range. Otherwise
it writes the saturating increment of the **original** cell at each
occurrence. Empty lists succeed. Reset marks between intervals.

1. Prove that retaining first occurrences preserves membership and
   bounds and yields a duplicate-free list. Prove that removing later
   writes leaves the snapshot result unchanged because each repeated
   write stores the same value.
2. Apply [`Grid.remaining`](experiments/05-activity-grid/Grid.lean) to
   that list with the starting grid as both arguments. It already
   handles arbitrary distinct in-bounds IDs and saturating increments.
   The older [sparse kernel](experiments/02-property-driven-updates/Sparse/Core.lean)
   uses wrapping addition. Do not import that arithmetic here.
3. Relate a model of [`once`](experiments/06-rust-grid/src/idiomatic.rs)
   to the first-occurrence fold. After every processed prefix the marks
   identify exactly the IDs already visited, including across the split
   between the two fragments. No deduplicated list is needed in Rust.
4. Model validation as a read-only pass ahead of mutation. Prove that
   rejection returns the starting array **and executes no cell writes**
   in the model, using an explicit write trace or an equivalent phase
   distinction. Equality of final arrays alone would allow rollback.
   A duplicate must never hide an invalid suffix. Validation may stop
   at the first invalid ID.

**Proof target.** Compose the two pieces for external batches. Structural
failure runs no intervals. For a well-framed batch the two models agree
on all six acceptance decisions and intermediate grids, continuing from
the unchanged grid after rejection. Include counterexamples for skipping
validation after a duplicate and for incrementing a nonsaturated cell
twice. Keep per-write evidence distinct from the observable state trace.

## 08.3 — What can we check about the executing Rust?

Use one mechanism first. Run the proved executable Lean specification
against the actual Cargo implementations on shared inputs, with an
explicitly enumerated small domain and targeted cases outside it. This
extends [the 06 corpus](experiments/06-rust-grid/corpus.py) with direct
observations that the previous full-grid traces could miss.

- Build the pinned crate with `--features selection`. Use a test-only
  adapter calling the real `Grid::decode` and `Grid::apply` methods.
  Compare [Native](experiments/06-rust-grid/src/matched.rs) for snapshot
  writes, Owned for materialised first occurrences and Borrowed for
  fragment traversal. Use identical initial cells. Owned and Borrowed
  share `once`, so agreement between those two alone is weak evidence.
- Observe the ordered decoded IDs **before** updating. A swap of the
  fragments can preserve all final cells and acceptance decisions.
  Expose the actual borrowed ID iterator to the adapter with a small
  behaviour-preserving extraction if necessary. Avoid a second Rust
  decoder in the test harness. Check rejection, diagnostics, each
  interval's acceptance and every cell. A panic is a failure.
- Retain the 17 original streams and their full service checks. Add a
  separate malformed-input set covering each rejection rule and multiple
  simultaneous faults. Include asymmetric byte patterns, different
  interleavings, duplicates spanning fragments, a rejected interval
  followed by a valid one and saturation boundaries. Keep exact unsigned
  integers through serialisation.
- For one width-one grid of eight cells, enumerate lists of length 0–4
  over `{0, 1, 2, 7, 8, 0xffffffff}` and every split between fragments,
  including both endpoints. Place them in interval zero, with the other
  five pairs empty and a fixed packet order. This gives **7,465 cases**
  before the targeted additions. Record the actual scope and counts.
- In disposable copies, swap the borrowed fragment traversal and
  separately let an invalid suffix through after a duplicate. Require
  the checks to detect each defect and save a small witness. Repeat
  after the iterator extraction or another small equivalent edit.
  Record which proofs, adapters and observations needed repair.

**Evidence boundary.** Passing the enumerated set establishes agreement
on the observed executions in that set. A Rust grid dump cannot establish
that the executing code made no writes on rejection. Record how Rust
orders validation and writes, and label source inspection separately.
If a universal claim about Rust remains open, identify the smallest
uncovered step and what a stronger correspondence mechanism would have
to establish. Stop here before investing in a verifier or a new frontend.

## Record and review

Produce a compact table for each claim with its domain, supporting
artefact, evidence type and remaining assumptions. In particular, separate
Lean kernel-checked statements, Rust type and lifetime guarantees, source
inspection and executable comparisons. Report the trusted adapter,
serialisation, library operations, toolchains and target. Assume ordinary
execution with sufficient resources. Record any narrower bounds.

Pin the source revisions and checked binaries. Provide reproduction
commands, axiom reports for the main theorems, deterministic inputs,
failure witnesses and observed results. Flag admitted lemmas and extra
assumptions as open obligations. Track one-time modelling, proof
and adapter work separately from clean and cached checking, building,
running the corpus and rechecking after an edit. Reuse existing tools
where possible. Conclude which evidence is worth keeping through the
source changes planned for [Experiment 09](darlington-rust-experiment-series.md#experiment-09--compilation-artefact-reuse-and-application-evolution).
