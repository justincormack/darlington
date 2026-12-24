# Experiment 17 — Can source optimisation replace compiler work?

**Completed.** [Results and conclusions](experiments/17-compiler-effort/report.md) ·
[Reproduction and audit](experiments/17-compiler-effort/reproduce.md)

## 17.1 — Freeze the comparison

Separate two questions. Can cheaper compilation of improved code meet
a fixed service target? Does improving source *reduce the gain from
extra compiler work* at a given boundary? Both effects can occur
independently. Compare runtime ratios, absolute time saved, build costs
and the selected pipeline. Use three applications and treat them as
case studies, without estimating population frequencies.

| Application | Original O | Direct improvement I | Persistently derived D |
|---|---|---|---|
| Activity grid | Materialised reports | Borrowed reports | Borrowing, split traversal and dense scan |
| ripgrep 15.1.0 | Upstream | Skip unnecessary hyperlink paths | Also defer ignore builders |
| Rust Unicode table generator | Rust 1.85.0 tool | One-pass range merge | Also avoid expanding irrelevant Unicode rows |

D retains a reference and a reproducible additional change. Also
materialise D from the direct tree and check identity. Persistence
alone cannot change the instructions of identical source compiled in
the same environment. Charge replay separately. These are nested
changes, with no claim that a conventional maintainer could not write D.

Compile every source with locked Rust 1.99.1 using Cargo release
with opt-level 1, ordinary Cargo release, and release with workspace
ThinLTO. Keep each application's remaining release settings unchanged.
PGO is a different treatment requiring training, outside this matrix.
If even the best source misses the target at O1 on an application,
include O2 on that application as a rescue search. Report the cheapest
observed qualifying configuration, never a global optimum.

## 17.2 — Compilation and edits

Time clean targets, unchanged warm Cargo invocations, a small caller
edit and then an implementation edit with prior dependencies retained.
These are warm release rebuilds with normal release incrementality.
Include compiler and linker time. Record wall time, CPU, peak RSS,
compiled units, binary size and identities. Rotate source and profile
order across repeated runs. Keep preparation, tests and derivation
separate. Report both clean and edit winners, allowing for build
noise. Check behaviour and runtime after the edits as well.

## 17.3 — Runtime and interaction

Compare matched inputs in shuffled paired rounds on CPU 4. Include
scheduled and external grid streams, source-tree search with differing
output and matching costs, and full generation of Unicode tables.
Check observable outputs before timing. Use two independent file
populations for search following 16. The grid's unit is a complete
service stream, the other two include startup. Do not pool raw times
across applications.

Set a fixed target of at most 1.05 times original ordinary release
per application and edit state. Use the median of nine within-round
geometric mean ratios over fixed cases, giving each equal weight.
Report stricter sensitivity requiring the eighth ratio to pass.
Show per-case regressions. Compare against the same reference for
every source. Report speed and cost tradeoffs even for failures.

For each compiler step form the ratio of higher-effort profile time to
cheaper-profile time on improved source, divided by the same ratio
on O. Above one means less return to the extra compiler work. Below
one means more. Require a change of at least 3% and a paired 95%
resampling interval excluding one for directional classification.
Call changes within 3% practically small only when the interval fits
inside the band. Leave other cases unresolved. Distinguish removal
of a slowdown from loss of a speedup. Report counts by application,
source and step with dependence explicit. Check for increased build
cost as a separate outcome. Inspect representative generated code
and follow up surprising interactions.
