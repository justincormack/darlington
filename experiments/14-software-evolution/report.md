# Experiment 14 — What does keeping an alternative buy?

[Plan](../../experiment-14-software-evolution.md)

## 14.1 — Freeze the comparison

**Aim.** Test whether maintaining runnable alternatives pays for itself
over a fixed slice of ripgrep development. No search for a favourable
window. [Setup](setup.sh) starts at 2ebd768d404952b5412997555b84b6ca2e20f8b8,
100 first-parent steps before the landmark. Commit the [digest](data/history.sha)
of 51 newline-terminated hashes before inspecting changes. A merge is
one transition. Use exported trees with no enclosing Git identity.

**Rehearsal.** On Debian x86-64, Ryzen 7 255, Rust 1.99.1, eight Cargo
jobs, revision zero (14.1.1) built in 7.52 s from a fresh release target.
This first disposable build picked up the enclosing project's revision.
Set GIT_CEILING_DIRECTORIES and rebuilt before use. Workspace library
and test targets excluding grep-pcre2 passed 1,114 with one ignored.
After those tests, a developer build took 0.40 s and appending a newline
to crates/core/main.rs took 0.33 s. Discard that edit. All ten visible
searches returned the expected exit codes, taking 20–24 ms each warm.
The planned window and full build matrix are feasible.

**Freeze.** Use the [Go 1.22.1 partitioner](corpus.py) and
[manifest hashes](data/partitions.json). Deduplicate source contents.
Include identical local exclusion rules in each partition. Use the
[fixed CLI](common.py) with one thread, CPU 4, warm files, output to
/dev/null for timing, captured outputs for checks. Count one each of
matching literal, absent literal, regex counts, dense printing and
glob traversal. Count dense printing five times in the sensitivity mix.
Keep reserve results sealed through revision 50. Rotate build order,
repeat clean builds at 0, 25 and 50. Use nine paired evaluation rounds.

Use the [planned budgets](../../experiment-14-software-evolution.md#workloads-and-budget)
as ceilings. Start clocks on dispatch. Record elapsed session spans,
external waiting and automated checks separately. No user labour
assumed. Token billing and active reasoning time are unavailable.
Both maintainers may automate quiet transitions with a written rule
and escalate exceptions. Limit discretionary machine checks to 15
minutes per branch in setup and 30 minutes per branch in maintenance.
Shared gates and evaluator measurements are separate. For discovery,
require passing tests and at least a 1% median paired bundle saving
with improvement in at least seven of nine development rounds. Compare
integration with the strongest constituent too. No candidate chosen
using future changes. Prefer direct edits if retaining evidence only
adds work.
