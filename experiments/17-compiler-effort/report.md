# Experiment 17 — Can source optimisation replace compiler work?

[Plan](../../experiment-17-compiler-effort.md) · [Host](data/host.txt)

## 17.1 — Scope and controls

**Aim.** Separate target attainment from a change in marginal return
to the compiler. The grid and ripgrep reuse source work from 07–12.
The third case is the Unicode table generator shipped in the Rust
1.85.0 source tree. It builds independently with a [locked dependency
set](unicode.lock). A feasibility run on Debian unicode-data 15.1.0-1
produced byte-identical tables twice (6,372 reported table bytes).

**Decision.** Use complete table generation with local Unicode data.
Keep optional test-file generation outside this workload. In all
three applications keep ordinary release as the target and use
ThinLTO as the high-effort configuration. In 12 the reported PGO
ratios B/A and D/C were both about 0.968. Combined gains there are
consistent with little interaction on a proportional scale. Test
the interaction directly here.

### What changes in source?

[Recipes](sources.py) · [Tree and replay identities](data/sources.json) ·
[Workloads](inputs.py) · [Input identities](data/inputs.json)

* **Grid.** Build one concrete service at a time from 06 with 09's
  two-delivery receiver. O materialises reports. I borrows fragments.
  D adds 10's [separate traversals and dense scan](../10-rust-compiler-optimisations/variants.py).
  Use six geometries for dense and strided scans, distinct and mixed
  reports, audit and ordinary callers. No cross-stream reuse.
* **Search.** Start at ripgrep af60c2d. I applies 12's [hyperlink
  edit](../12-profile-guided-improvement/patches/hyperlink.patch).
  D adds the [lazy ignore builder](../12-profile-guided-improvement/patches/ignore.patch).
  Use two newly created copies of 12's 799-file first partition with
  four query patterns. It is a known corpus with different queries.
  The CLI contract excludes debug logs, inaccessible paths and
  concurrent changes. Avoid treating replicas as independent programs.
* **Unicode.** I replaces repeated pairing of adjacent scalar ranges
  with [one pass](merge.rs) over valid nonempty ordered ranges. After
  each step the prefix contains the maximal coalesced runs so far.
  D also [skips irrelevant ranges](filter.rs) before expansion.
  In ucd-parse 0.1.14 the expander copies the opening record, changing
  only codepoint and name. On well-formed paired endpoints, if no
  boundary can contribute a selected category or simple mapping,
  neither can any expanded row. Special casing is handled separately.
  Otherwise retain all rows. Test this fallback with a synthetic
  numeric range. Only official table generation is timed.

I and D are choices of implementation. The extra changes in D could
also be committed directly. A separate control starts from O, applies
both steps and compares the complete file set with D constructed
from I. All 45 replays matched, including after both edits. Median
time including copying and hashing was 1.0 ms for the grid, 26.2 ms
for search and 0.95 ms for Unicode. No compiler time is charged for
unused alternatives. These checks establish reproducibility of the
source, not correctness of its transformations.

### Measurement commitments

[Build runner](build.py) · [Fixed toolchain](data/host.txt)

Run three shuffled sequences per cell using eight Cargo jobs on
Debian 13, Ryzen 7 255, x86-64, rustc 1.99.1 and LLVM 23. Rotate the
first application across rounds. Each sequence removes the Cargo
target and starts at a fixed path with dependencies already fetched.
Keep the target for the next three invocations. First make no change,
then change the caller, then the inner implementation. Leave the
caller change in place. Count wall time from Cargo invocation through
linking. Record GNU time CPU and maximum RSS and actual compiler
invocations. A no-op is a cache check. A warm release rebuild uses
Cargo artefact reuse without enabling rustc incremental mode.

| App | Caller edit | Further implementation edit |
|---|---|---|
| Grid | Invalid repetition diagnostic | Wrapping reduction iterator |
| Search | Refactor broken-pipe handling | Express empty ignore set via length |
| Unicode | Missing output argument diagnostic | Iterate over mappings by reference |

All intended diagnostics must agree across implementations within
a revision. These are small local edits. The Unicode tool is a single
binary crate, so neither edit can save compilation of a separate
application library.
